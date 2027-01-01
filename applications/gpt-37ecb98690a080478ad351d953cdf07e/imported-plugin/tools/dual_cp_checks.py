"""Portable direct-argv validators for DUAL-CP. No provider or production calls."""

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

from dual_cp_media import compare, observe, ratio, rational


ROOT = Path(__file__).resolve().parent.parent
REFERENCES = ROOT / 'skills' / 'character-performance-direction' / 'references' / 'dual-cp'
MODES = {'SINGLE', 'DUAL'}
LAYOUTS = {'PERSON', 'FULLSCREEN_ASSET', 'PIP_ASSET_MAIN', 'PIP_PERSON_MAIN'}
CONTENT_KINDS = {'SCRIPTURE_SLIDE', 'ILLUSTRATION', 'PHOTO'}


def digest(value):
    data = json.dumps(value, ensure_ascii=True, separators=(',', ':'), sort_keys=True).encode('ascii')
    return hashlib.sha256(data).hexdigest()


def identifier(value):
    return isinstance(value, str) and bool(value.strip())


def locked_approval(record, subject, revision):
    return bool(isinstance(record, dict) and record.get('decision') == 'APPROVE'
                and identifier(record.get('receipt_id'))
                and (record.get('subject'), record.get('revision')) == (subject, revision))


def check_workflow(data):
    workflow = data['workflow']
    filename = {'WF-CP01': 'wf-cp01.json', 'WF-CP03': 'wf-cp03.json'}[workflow]
    graph = json.loads((REFERENCES / filename).read_bytes())
    state = data['state']
    row = next((row for row in graph['states'] if row['id'] == state), None)
    event = data['event']
    if row is None or event not in row['transitions'] or state in graph['terminal_states']:
        return ['WORKFLOW_EDGE_NOT_ALLOWED'], {}
    target = row['transitions'][event]
    mode = data.get('mode')
    projected = False
    if mode is None and data.get('legacy_single_evidence_id') and workflow == 'WF-CP01':
        mode, projected = 'SINGLE', True
    pause_or_stop = target.startswith(('PAUSE_', 'END_STOP', 'END_DECLINED', 'END_CP03_STOP'))
    if data.get('previous_mode') and data['previous_mode'] != mode and state not in {'START', 'INTENT'} and not pause_or_stop:
        return ['MODE_CHANGE_REQUIRES_NEW_SCOPE'], {}
    if data.get('scope') == 'FULL' and state not in {'START'} and mode not in MODES and not pause_or_stop:
        return ['PERFORMANCE_MODE_REQUIRED'], {}
    approvals = data.get('approvals', {})
    dependencies = data.get('current_gate_revisions', {})
    # Each approved forward edge binds to its actual gate revision. Pause and correction edges remain available.
    gate_for_edge = {
        'exact_source_confirmed': 'G1', 'owner_approved_profile_and_visual_basis': 'G2',
        'owner_approved_intent': 'G3', 'owner_accepts_target_compatible_or_explicit_revised_intent': 'G4',
        'owner_explicitly_waives_sample': 'G5', 'owner_approved_exact_full_action': 'G6',
        'owner_accepts_reviewed_full_result': 'G7', 'verified_confirmed_source': 'SOURCE_READY',
        'owner_approves_exact_current_plan': 'PLAN', 'current_compatible_action_explicitly_authorized': 'EXEC',
        'owner_accepts_current_actual_output': 'FINAL',
    }
    gate = gate_for_edge.get(event)
    if gate in {'G6', 'G7'} and data.get('scope') != 'FULL':
        return ['FULL_PERFORMANCE_SCOPE_REQUIRED'], {}
    needed = {gate} if gate else set()
    if target == 'END_ACCEPTED':
        needed.update(f'G{number}' for number in range(1, 8))
    elif target == 'END_CP03_ACCEPTED':
        needed.update({'SOURCE_READY', 'PLAN', 'EXEC', 'FINAL'})
    if event == 'resume_same_state_after_revalidation' and not identifier(data.get('revalidation_id')):
        return ['RESUME_REVALIDATION_REQUIRED'], {}
    if needed and not all(identifier(dependencies.get(key)) and
                          locked_approval(approvals.get(key), key, dependencies[key]) for key in needed):
        return ['GATE_APPROVAL_MISSING_OR_STALE'], {}
    return [], {'next_state': target, 'mode': mode, 'legacy_read_only_projection': projected}


def validate_approved_speaker_mapping(data, speakers, turns):
    """Compare against independently retained G1 speaker assignment; never derive approval from draft turns."""
    record = data.get('approved_speaker_by_utterance')
    if record is None:
        return ['APPROVED_SPEAKER_MAPPING_REQUIRED']
    if not isinstance(record, dict):
        return ['APPROVED_SPEAKER_MAPPING_INVALID']
    current_source_revision = data.get('current_source_revision')
    current_approval_revision = data.get('current_speaker_approval_revision')
    if not identifier(current_source_revision) or not identifier(current_approval_revision):
        return ['CURRENT_SPEAKER_APPROVAL_REFERENCE_REQUIRED']
    if (record.get('source_revision') != current_source_revision
            or record.get('source_sha256') != data['approved_source_sha256']):
        return ['APPROVED_SPEAKER_MAPPING_STALE']
    assignments = record.get('utterances')
    if not isinstance(assignments, list) or not assignments:
        return ['APPROVED_SPEAKER_MAPPING_INVALID']
    approved = {}
    for row in assignments:
        if (not isinstance(row, dict) or not identifier(row.get('utterance_id'))
                or not identifier(row.get('speaker_id')) or row['speaker_id'] not in speakers
                or type(row.get('source_start')) is not int or type(row.get('source_end')) is not int
                or not 0 <= row['source_start'] < row['source_end'] <= len(data['source_text'])
                or row['utterance_id'] in approved):
            return ['APPROVED_SPEAKER_MAPPING_INVALID']
        approved[row['utterance_id']] = row
    revision = digest({'source_revision': record['source_revision'],
                       'source_sha256': record['source_sha256'], 'utterances': assignments})
    if revision != current_approval_revision:
        return ['APPROVED_SPEAKER_MAPPING_STALE']
    if not locked_approval(record.get('approval'), 'G1_SPEAKER_ASSIGNMENT', revision):
        return ['APPROVED_SPEAKER_APPROVAL_MISSING_OR_STALE']
    if set(approved) != {turn['id'] for turn in turns}:
        return ['APPROVED_SPEAKER_MAPPING_COVERAGE_MISMATCH']
    issues = []
    for turn in turns:
        row = approved[turn['id']]
        if (row['source_start'], row['source_end']) != (turn['source_start'], turn['source_end']):
            issues.append('APPROVED_SPEAKER_SPAN_MISMATCH:' + turn['id'])
        if row['speaker_id'] != turn['speaker_id']:
            issues.append('APPROVED_SPEAKER_MISMATCH:' + turn['id'])
    return issues


def validate_speakers(data):
    mode, roster, turns, text = (data[key] for key in ('mode', 'roster', 'turns', 'source_text'))
    if data.get('approved_source_sha256') != hashlib.sha256(text.encode('utf-8')).hexdigest():
        return ['APPROVED_SOURCE_DIGEST_MISMATCH'], {}
    expected = {'SINGLE': 1, 'DUAL': 2}[mode]
    speakers = {profile['id'] for profile in roster}
    if len(roster) != expected or len(speakers) != expected:
        return ['ROSTER_CARDINALITY_OR_ID_INVALID'], {}
    if mode == 'DUAL' and any(not all(identifier(row.get(key)) for key in ('role', 'voice', 'tone', 'expression')) for row in roster):
        return ['DUAL_CHARACTER_BASIS_INCOMPLETE'], {}
    locked_spans = [(row['start'], row['end']) for row in data['locked_spoken_spans']]
    if len(set(locked_spans)) != len(locked_spans):
        return ['LOCKED_SPAN_DUPLICATE'], {}
    seen_ids, used, actual_spans = set(), set(), []
    previous_end, previous_span = 0, 0
    for turn in turns:
        speaker, utterance = turn['speaker_id'], turn['id']
        start, end = turn['start_ms'], turn['end_ms']
        lo, hi = turn['source_start'], turn['source_end']
        if utterance in seen_ids or speaker not in speakers:
            return ['TURN_ID_OR_SPEAKER_INVALID'], {}
        if not previous_end <= start < end <= data['plan_duration_ms']:
            return ['PLANNED_TURN_TIMING_INVALID'], {}
        if not previous_span <= lo < hi <= len(text) or turn['text'] != text[lo:hi] or not identifier(turn.get('direction')):
            return ['EXACT_ORDERED_SPEECH_REQUIRED'], {}
        if mode == 'DUAL' and (turn.get('listener_id') not in speakers - {speaker} or not identifier(turn.get('listener_cue'))):
            return ['DISTINCT_LISTENER_AND_CUE_REQUIRED'], {}
        seen_ids.add(utterance)
        used.add(speaker)
        actual_spans.append((lo, hi))
        previous_end, previous_span = end, hi
    if actual_spans != locked_spans or used != speakers:
        return ['LOCKED_SPEECH_OR_SPEAKER_COVERAGE_INCOMPLETE'], {}
    if mode == 'DUAL':
        issues = validate_approved_speaker_mapping(data, speakers, turns)
        if issues:
            return issues, {}
    return [], {'turn_ids': [item['id'] for item in turns], 'mode': mode, 'speaker_count': len(speakers)}


def validate_timeline(data):
    observations = data['utterances']
    if data['utterance_ids'] != [item['id'] for item in observations] or len(set(data['utterance_ids'])) != len(observations):
        return ['ACTUAL_UTTERANCE_COVERAGE_MISMATCH'], {}
    duration = ratio(data['duration'])
    previous_end = 0
    timing_issues = []
    for row in observations:
        if row['start'] is None or row['end'] is None:
            timing_issues.append('ACTUAL_UTTERANCE_TIMING_UNKNOWN:' + row['id'])
            continue
        start, end = ratio(row['start']), ratio(row['end'])
        if row.get('speaker_id') != data['speaker_by_utterance'].get(row['id']) or not identifier(row.get('evidence_id')):
            timing_issues.append('ACTUAL_SPEAKER_OR_OBSERVATION_UNVERIFIED:' + row['id'])
        if not previous_end <= start < end <= duration:
            timing_issues.append('ACTUAL_UTTERANCE_TIMING_INVALID:' + row['id'])
        previous_end = end
    input_revision = digest({key: value for key, value in data.items() if key != 'confirmation'})
    verified = locked_approval(data.get('confirmation'), 'ACTUAL_TIMELINE', input_revision)
    if not verified or data['observation_basis'] != 'OWNER_REVIEWED_AV':
        timing_issues.append('ACTUAL_OWNER_REVIEW_REQUIRED')
    details = {'timeline_revision': input_revision, 'status': 'CONFIRMED' if not timing_issues else 'REVIEW_REQUIRED',
               'master_sha256': data['master_sha256'], 'clock_revision': data['clock_revision'],
               'utterances': observations, 'duration': rational(duration)}
    return timing_issues, details


def validate_readiness(data):
    master, clock, timeline = (data[key] for key in ('master', 'clock', 'timeline'))
    if data['origin'] not in {'NATIVE_ACCEPTED', 'BOUNDED_IMPORT'}:
        return ['SOURCE_ORIGIN_UNSUPPORTED'], {}
    if data.get('composition_selected') is not True:
        return ['COMPOSITION_MUST_BE_SELECTED'], {}
    if master['mode'] not in MODES or master.get('rights_state') != 'VERIFIED' or not identifier(master.get('rights_evidence_id')):
        return ['MASTER_RIGHTS_OR_MODE_UNVERIFIED'], {}
    if (clock['master_sha256'] != master['sha256'] or timeline['master_sha256'] != master['sha256']
            or timeline['clock_revision'] != clock['revision'] or timeline['status'] != 'CONFIRMED'
            or clock['status'] != 'CONFIRMED' or ratio(clock['duration']) <= 0):
        return ['MASTER_CLOCK_TIMELINE_NOT_CURRENT'], {}
    origin_receipt = 'G7' if data['origin'] == 'NATIVE_ACCEPTED' else 'IMPORT_READY'
    if not locked_approval(data['origin_receipt'], origin_receipt, master['revision']):
        return ['SOURCE_ACCEPTANCE_UNVERIFIED'], {}
    if data['origin'] == 'NATIVE_ACCEPTED' and data.get('source_workflow_state') != 'END_ACCEPTED':
        return ['NATIVE_TERMINAL_EVIDENCE_REQUIRED'], {}
    payload = {'origin': data['origin'], 'master': master, 'clock': clock, 'timeline': timeline,
               'origin_receipt_id': data['origin_receipt']['receipt_id']}
    payload['edit_handoff_revision'] = digest(payload)
    payload['source_fidelity_limited'] = data['origin'] == 'BOUNDED_IMPORT' and not data.get('canonical_source_available', False)
    return [], payload


def normalized_box(box):
    x, y, width, height = (ratio(box[key]) for key in ('x', 'y', 'width', 'height'))
    return x >= 0 and y >= 0 and width > 0 and height > 0 and x + width <= 1 and y + height <= 1


def intersects(first, second):
    ax, ay, aw, ah = (ratio(first[key]) for key in ('x', 'y', 'width', 'height'))
    bx, by, bw, bh = (ratio(second[key]) for key in ('x', 'y', 'width', 'height'))
    return ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah


def validate_composition(data):
    duration = ratio(data['duration'])
    if duration <= 0:
        return ['MASTER_DURATION_REQUIRED'], {}
    assets = {row['id']: row for row in data['assets']}
    if len(assets) != len(data['assets']):
        return ['ASSET_ID_DUPLICATE'], {}
    cursor = 0
    output, ids = [], set()
    for event in data['events']:
        start = ratio(event['start'])
        end = duration if event['end'] == 'END_OF_MASTER' else ratio(event['end'])
        layout, key = event['layout'], event['id']
        if key in ids or not cursor <= start < end <= duration or layout not in LAYOUTS:
            return ['SCHEDULE_ORDER_RANGE_OR_ID_INVALID'], {}
        if cursor < start:
            output.append({'layout': 'PERSON', 'start': rational(cursor), 'end': rational(start)})
        if layout == 'PERSON' and event.get('asset_id'):
            return ['PERSON_INTERVAL_ASSET_CONFLICT'], {}
        if layout != 'PERSON':
            asset = assets.get(event.get('asset_id'))
            if not asset or asset['kind'] not in CONTENT_KINDS or asset['rights_state'] != 'VERIFIED' or not identifier(asset.get('rights_evidence_id')):
                return ['COMPOSITION_ASSET_OR_RIGHTS_UNVERIFIED'], {}
            if asset['kind'] == 'SCRIPTURE_SLIDE' and not (
                all(identifier(asset.get(k)) for k in ('scripture_reference', 'translation', 'exact_text', 'text_evidence_id'))
                and type(asset.get('page')) is int and asset['page'] >= 1
            ):
                return ['SCRIPTURE_TEXT_VERSION_OR_PAGE_UNVERIFIED'], {}
            if not identifier(event.get('reason')) or event.get('anchor_id') not in data['confirmed_anchor_ids']:
                return ['CONFIRMED_SEMANTIC_ANCHOR_REQUIRED'], {}
        if layout.startswith('PIP_'):
            box = event.get('pip_box')
            if not box or not normalized_box(box) or event.get('fit') != 'CONTAIN':
                return ['PIP_GEOMETRY_OR_ASPECT_POLICY_INVALID'], {}
            if any(not normalized_box(region) or intersects(box, region) for region in event.get('protected_regions', [])):
                return ['PIP_PROTECTED_REGION_CONFLICT'], {}
        output.append({**event, 'start': rational(start), 'end': rational(end)})
        ids.add(key)
        cursor = end
    if cursor < duration:
        output.append({'layout': 'PERSON', 'start': rational(cursor), 'end': rational(duration)})
    return [], {'schedule_revision': digest({'handoff': data['edit_handoff_revision'], 'schedule': output,
                                            'assets': data['assets']}), 'schedule': output,
                'end_of_master': rational(duration), 'audio_mapping': 'UNCHANGED_MASTER_CLOCK'}


def map_target(data):
    schedule = data['schedule']
    duration = ratio(data['end_of_master'])
    if not schedule or duration <= 0:
        return ['APPROVED_SCHEDULE_REQUIRED'], {}
    cursor = 0
    for row in schedule:
        if ratio(row['start']) != cursor or ratio(row['end']) <= cursor:
            return ['CANONICAL_SCHEDULE_COVERAGE_INVALID'], {}
        cursor = ratio(row['end'])
    if cursor != duration:
        return ['CANONICAL_SCHEDULE_COVERAGE_INVALID'], {}
    result = {'l1_schedule_revision': data['schedule_revision'], 'l1_schedule': schedule,
              'l2_status': 'NOT_REQUESTED', 'canonical_audio_mapping': 'UNCHANGED_MASTER_CLOCK'}
    target = data.get('target')
    if not target:
        return [], result
    if not target.get('capability_current') or not identifier(target.get('evidence_id')):
        return ['TARGET_CAPABILITY_UNVERIFIED'], {**result, 'l2_status': 'HOLD'}
    fps = ratio(target['fps']) if target['grid'] == 'CFR' else None
    points = [ratio(point) for point in target.get('presentation_points', [])]
    if (fps is not None and fps <= 0) or (fps is None and (not points or points[0] != 0 or points != sorted(set(points)))):
        return ['TARGET_PRESENTATION_GRID_UNVERIFIED'], {**result, 'l2_status': 'HOLD'}
    allowed = set(target['layouts'])
    derived = []
    for row in schedule:
        mapped = []
        for boundary in (ratio(row['start']), ratio(row['end'])):
            if boundary == duration:
                mapped.append(duration)
            elif fps is not None:
                mapped.append(math.ceil(boundary * fps) / fps)
            else:
                mapped.append(next((point for point in points if point >= boundary), duration))
        if row['layout'] not in allowed or not mapped[0] < mapped[1] <= duration:
            return ['TARGET_LAYOUT_OR_QUANTIZATION_CONFLICT'], {**result, 'l2_status': 'HOLD'}
        derived.append({**row, 'requested_start': row['start'], 'requested_end': row['end'],
                        'effective_start': rational(mapped[0]), 'effective_end': rational(mapped[1])})
    return [], {**result, 'l2_status': 'DERIVED', 'derived_schedule': derived, 'target_evidence_id': target['evidence_id']}


def validate_scope(data):
    current, records = data['current_revisions'], data['records']
    identifiers = {row['id'] for row in records}
    if len(identifiers) != len(records):
        return ['DEPENDENCY_RECORD_ID_DUPLICATE'], {}
    stale = {row['id'] for row in records if any(current.get(key) != rev for key, rev in row['dependencies'].items())}
    for _ in records:
        affected = {row['id'] for row in records if stale.intersection(row.get('upstream_ids', []))}
        if affected <= stale:
            break
        stale |= affected
    details = {'stale': sorted(stale), 'unaffected': sorted(identifiers - stale)}
    action = data.get('action')
    if not action:
        return [], details
    if any(key not in identifiers or key in stale for key in action['depends_on']):
        return ['ACTION_DEPENDENCY_NOT_CURRENT'], details
    if action.get('job_state') in {'UNKNOWN', 'PENDING', 'RUNNING'}:
        return ['PRIOR_JOB_RECONCILIATION_REQUIRED'], details
    required = {'EXEC'} | {key for key, value in action['effects'].items() if value}
    approvals = data.get('action_approvals', {})
    action_rev = digest(action)
    if not all(locked_approval(approvals.get(key), key, action_rev) for key in required):
        return ['EXACT_ACTION_SCOPE_NOT_AUTHORIZED'], details
    return [], {**details, 'scope_receipts_match': True, 'action_revision': action_rev}


def media_clock(data):
    return observe(data)


def av_evidence(data):
    if not data['checkpoints']:
        return ['PRESENTATION_CHECKPOINTS_REQUIRED'], {}
    return compare(data['source'], data['result'], data['checkpoints'])


OPERATIONS = {
    'workflow-projection': check_workflow, 'speaker-turns': validate_speakers,
    'media-clock': media_clock, 'master-timeline': validate_timeline, 'source-readiness': validate_readiness,
    'composition-plan': validate_composition, 'target-handoff': map_target,
    'revision-and-scope': validate_scope, 'av-evidence': av_evidence,
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=OPERATIONS)
    operation = parser.parse_args().operation
    try:
        data = json.load(sys.stdin)
        issues, details = OPERATIONS[operation](data)
    except ModuleNotFoundError as error:
        issues, details = ['LOCAL_MEDIA_DEPENDENCY_UNAVAILABLE'], {'dependency': error.name}
    except (AttributeError, ValueError, ZeroDivisionError, TypeError, KeyError, OSError, RuntimeError) as error:
        problem = str(error)
        is_code = problem.isascii() and problem.isupper() and problem.replace('_', '').isalpha()
        issues = [problem if is_code else 'INPUT_OR_LOCAL_EVIDENCE_INVALID']
        details = {'failure_type': type(error).__name__}
    json.dump({'operation': operation, 'status': 'HOLD' if issues else 'PASS',
               'issues': issues, 'details': details}, sys.stdout, ensure_ascii=True, sort_keys=True)
    print()


if __name__ == '__main__':
    main()
