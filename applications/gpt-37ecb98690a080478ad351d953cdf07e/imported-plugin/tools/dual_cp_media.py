"""Read-only presentation evidence. Keep decoder observations separate from owner decisions."""

import hashlib
from fractions import Fraction
from pathlib import Path


def file_digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def ratio(value):
    if type(value) is int:
        return Fraction(value)
    if not isinstance(value, str) or len(value) > 70:
        raise ValueError('EXACT_RATIONAL_REQUIRED')
    fields = value.split('/')
    if len(fields) != 2 or not fields[0].removeprefix('-').isdigit() or not fields[1].isdigit():
        raise ValueError('EXACT_RATIONAL_REQUIRED')
    return Fraction(int(fields[0]), int(fields[1]))


def rational(value):
    return f'{value.numerator}/{value.denominator}'


def media_path(root, name, digest):
    relative = Path(name)
    if relative.is_absolute() or relative.anchor or '..' in relative.parts or ':' in name:
        raise ValueError('MEDIA_PATH_OUT_OF_SCOPE')
    workspace = Path(root).resolve(strict=True)
    path = (workspace / relative).resolve(strict=True)
    if not path.is_relative_to(workspace) or not path.is_file():
        raise ValueError('MEDIA_PATH_OUT_OF_SCOPE')
    if file_digest(path) != digest:
        raise ValueError('MEDIA_DIGEST_MISMATCH')
    return path


def decode_track(av, path, index, kind, image_times):
    audio = hashlib.sha256()
    images = {}
    with av.open(str(path), mode='r') as container:
        tracks = [stream for stream in container.streams if stream.index == index and stream.type == kind]
        if len(tracks) != 1:
            raise ValueError('SELECTED_TRACK_UNAVAILABLE')
        track, = tracks
        first = previous = last_end = fallback_end = None
        gaps = []
        durations = set()
        monotonic = True
        complete_durations = True
        count = 0
        formats = set()
        requested = sorted(image_times, reverse=True)
        for frame in container.decode(track):
            count += 1
            if frame.pts is None or frame.time_base is None:
                raise ValueError('FRAME_PTS_UNAVAILABLE')
            point = Fraction(frame.pts) * frame.time_base
            duration = getattr(frame, 'duration', 0)
            if first is None:
                first = point
            if previous is not None:
                monotonic &= point > previous
                durations.add(point - previous)
            if last_end is not None and point != last_end:
                gaps.append([rational(last_end), rational(point)])
            previous = point
            last_end = point + duration * frame.time_base if duration > 0 else None
            complete_durations &= last_end is not None
            if kind == 'audio':
                channels = len(frame.layout.channels)
                formats.add((frame.format.name, frame.layout.name, frame.sample_rate))
                unit = frame.format.bytes * (1 if frame.format.is_planar else channels)
                fallback_end = point + Fraction(frame.samples, frame.sample_rate)
                # Hash interleaved samples independently of container packet boundaries.
                if frame.format.is_planar:
                    planes = [bytes(plane) for plane in frame.planes]
                    if len(planes) != channels:
                        raise ValueError('AUDIO_PLANE_LAYOUT_UNSUPPORTED')
                    for sample in range(0, frame.samples * unit, unit):
                        audio.update(b''.join(plane[sample:sample + unit] for plane in planes))
                else:
                    audio.update(bytes(frame.planes[0])[:frame.samples * unit])
            elif requested:
                while requested and requested[-1] < point:
                    requested.pop()
                while requested and last_end is not None and point <= requested[-1] < last_end:
                    target = requested.pop()
                    rgb = frame.reformat(format='rgb24')
                    plane = rgb.planes[0]
                    buffer = bytes(plane)
                    visible = hashlib.sha256()
                    for line in range(frame.height):
                        start = line * plane.line_size
                        visible.update(buffer[start:start + frame.width * 3])
                    frame_hash = visible.hexdigest()
                    images[rational(target)] = {'pts': rational(point), 'rgb_sha256': frame_hash,
                                                'size': [frame.width, frame.height]}
        if first is None:
            raise ValueError('SELECTED_TRACK_EMPTY')
        metadata_end = (track.start_time + track.duration) * track.time_base if (
            track.start_time is not None and track.duration is not None and track.time_base is not None) else None
        return {
            'stream_index': index, 'type': kind, 'frames': count, 'start': rational(first),
            'end': rational(last_end) if last_end is not None else None,
            'decoded_sample_end': rational(fallback_end) if fallback_end is not None else None,
            'stream_metadata_end': rational(metadata_end) if metadata_end is not None else None,
            'stream_time_base': rational(track.time_base) if track.time_base is not None else None,
            'pts_steps': sorted(rational(step) for step in durations),
            'monotonic': monotonic, 'all_frame_durations_observed': complete_durations,
            'pts_discontinuities': gaps,
            'pcm_sha256': audio.hexdigest() if kind == 'audio' else None,
            'audio_formats': [list(item) for item in sorted(formats)], 'sampled_video': images,
        }


def observe(request, timepoints=()):
    if request.get('read_authorized') is not True:
        raise ValueError('MEDIA_READ_NOT_AUTHORIZED')
    import av

    path = media_path(request['workspace_root'], request['path'], request['sha256'])
    origin = ratio(request['origin'])
    requested = [origin + ratio(point) for point in timepoints]
    video = decode_track(av, path, request['video_stream'], 'video', requested)
    audio = decode_track(av, path, request['audio_stream'], 'audio', ())
    if file_digest(path) != request['sha256']:
        raise ValueError('MEDIA_CHANGED_DURING_READ')
    issues = []
    for track in (video, audio):
        if not track['monotonic'] or track['pts_discontinuities']:
            issues.append('TRACK_PRESENTATION_DISCONTINUITY')
        if not track['all_frame_durations_observed'] or track['end'] is None:
            issues.append('EFFECTIVE_FRAME_DURATION_UNRESOLVED')
        if track['end'] is not None and track['stream_metadata_end'] is not None and (
            track['end'] != track['stream_metadata_end']
        ):
            issues.append('STREAM_ENDPOINT_RECONCILIATION_REQUIRED')
        if ratio(track['start']) < origin:
            issues.append('COMMON_ORIGIN_RECONCILIATION_REQUIRED')
    if min(ratio(video['start']), ratio(audio['start'])) != origin:
        issues.append('COMMON_ORIGIN_RECONCILIATION_REQUIRED')
    if audio['end'] != video['end']:
        issues.append('TAIL_COVERAGE_REVIEW_REQUIRED')
    end = max(ratio(track['end']) for track in (video, audio)) if video['end'] and audio['end'] else None
    details = {
        'sha256': request['sha256'], 'presentation_origin': rational(origin), 'video': video,
        'audio': audio, 'duration': rational(end - origin) if end is not None and end > origin else None,
        'decoder': 'PyAV', 'decoder_version': av.__version__,
        'evidence_scope': 'Decoded presentation observations; edit-list and priming interpretation must be reviewed.',
    }
    return sorted(set(issues)), details


def compare(source, result, checkpoints):
    times = [item['time'] for item in checkpoints]
    source_issues, master = observe(source, times)
    result_issues, output = observe(result, times)
    issues = ['SOURCE:' + issue for issue in source_issues] + ['RESULT:' + issue for issue in result_issues]
    ma, oa = master['audio'], output['audio']
    master_origin, output_origin = ratio(master['presentation_origin']), ratio(output['presentation_origin'])
    if ma['pcm_sha256'] != oa['pcm_sha256'] or ma['audio_formats'] != oa['audio_formats']:
        issues.append('DECODED_AUDIO_CONTENT_REVIEW_REQUIRED')
    if ratio(ma['start']) - master_origin != ratio(oa['start']) - output_origin or (
        ma['end'] and oa['end'] and ratio(ma['end']) - master_origin != ratio(oa['end']) - output_origin
    ) or master['duration'] != output['duration']:
        issues.append('ORIGINAL_AUDIO_TIME_MAPPING_MISMATCH')
    samples = []
    for item in checkpoints:
        time = ratio(item['time'])
        before = master['video']['sampled_video'].get(rational(master_origin + time))
        after = output['video']['sampled_video'].get(rational(output_origin + time))
        exact = bool(before and after and before['size'] == after['size']
                     and before['rgb_sha256'] == after['rgb_sha256'])
        if item['layout'] == 'PERSON' and not exact:
            issues.append('RETURN_FRAME_REVIEW_REQUIRED:' + rational(time))
        elif item['layout'] != 'PERSON':
            issues.append('COMPOSITION_VISUAL_MAPPING_REVIEW_REQUIRED:' + rational(time))
        samples.append({'time': rational(time), 'layout': item['layout'], 'source': before,
                        'output': after, 'exact_decoded_frame_match': exact})
    return sorted(set(issues)), {'source': master, 'result': output, 'samples': samples,
                                 'owner_audiovisual_review_required': True}
