"""W1 reader recipe. Receives a trusted adapter envelope as JSON on stdin."""
import argparse
import hashlib
import json
import re
import stat
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "tools" / "cbc_source_manifest.json"
VERSE = re.compile(r"^(\S+)\s+([0-9]+):([0-9]+)(?:[-–]([0-9]+))?(?:[ \t]+(.*))?$")
HEADING = re.compile(r"^#{1,4}\s+(\S.*)$")
MAX_CHARS = 6000

class Unavailable(Exception):
    pass

def check_path(path):
    for parent in (*reversed(path.parents), path):
        info = parent.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 1024:
            raise Unavailable("unsafe_path")
    if not path.is_file():
        raise Unavailable("missing_source")

def read_pinned(root, record):
    path = root / record["filename"]
    if path.parent != root:
        raise Unavailable("unsafe_path")
    try:
        check_path(path)
        with path.open("rb") as handle:
            raw = handle.read(record["size"] + 1)
    except OSError as exc:
        raise Unavailable("missing_source") from exc
    if len(raw) != record["size"] or hashlib.sha256(raw).hexdigest() != record["sha256"]:
        raise Unavailable("digest_mismatch")
    return raw.decode("utf-8-sig").splitlines()

def eligible(record, context):
    return [context["skill"], context["purpose"]] in record["routes"]

def knowledge(operation, manifest, corpus, request):
    context = request["context"]
    if operation == "cbc-find-knowledge":
        ids = request["source_ids"]
        if not ids or len(ids) > 15:
            raise Unavailable("invalid_selection")
        results = []
        stage = request.get("stage")
        if stage is not None and not 1 <= stage <= 10:
            raise Unavailable("invalid_stage")
        for source_id in dict.fromkeys(ids):
            record = manifest["sources"].get(source_id)
            if not record or record["class"] == "cuv" or not eligible(record, context):
                continue
            results.extend(dict(item, source_id=source_id) for item in record["sections"])
        if not results:
            raise Unavailable("no_eligible_section")
        return {"status":"ok","candidates":results}
    record = manifest["sources"].get(request["source_id"])
    if not record or record["class"] == "cuv" or not eligible(record, context):
        raise Unavailable("denied")
    section = next((s for s in record["sections"] if s["id"] == request["section_id"]), None)
    if section is None:
        raise Unavailable("no_eligible_section")
    lines = read_pinned(corpus, record)
    span = lines[section["start"] - 1:section["end"]]
    if not span or not HEADING.fullmatch(span[0]):
        raise Unavailable("invalid_locator")
    return result(record, request["source_id"], [{"start":section["start"],"end":section["end"],"text":"\n".join(span)}], manifest)

def result(record, source_id, spans, manifest):
    if not spans or sum(len(s["text"]) for s in spans) > MAX_CHARS:
        raise Unavailable("bounds_exceeded")
    return {"status":"ok","source_id":source_id,"source_class":record["class"],
            "sha256":record["sha256"],"revision":manifest["revision"],"spans":spans}

def scripture(manifest, corpus, request):
    book = manifest["book_aliases"].get(request["book"])
    if book is None:
        raise Unavailable("invalid_book")
    source_id = manifest["books"][book]
    record = manifest["sources"][source_id]
    if not eligible(record, request["context"]):
        raise Unavailable("denied")
    start, end = tuple(request["start"]), tuple(request["end"])
    if len(start) != 2 or len(end) != 2 or min(*start,*end) < 1 or start > end or end[0] - start[0] > 1:
        raise Unavailable("invalid_range")
    lines = read_pinned(corpus, record)
    rows = {}
    for index, line in enumerate(lines, 1):
        match = VERSE.fullmatch(line)
        if not match or match[1] != book:
            continue
        chapter, low, high = int(match[2]), int(match[3]), int(match[4] or match[3])
        if low < 1 or high < low or high - low > 200:
            continue
        for verse in range(low, high + 1):
            rows.setdefault((chapter, verse), []).append((index, low, high, match[5]))
    expected = manifest["chapter_ends"].get(book, {})
    spans, used = [], set()
    for chapter in range(start[0], end[0] + 1):
        low = start[1] if chapter == start[0] else 1
        high = end[1] if chapter == end[0] else expected.get(str(chapter))
        if not high or high < low or high - low > 200:
            raise Unavailable("invalid_or_unverified_chapter_end")
        for verse in range(low, high + 1):
            matches = rows.get((chapter, verse), [])
            if len(matches) != 1 or not matches[0][3] or not matches[0][3].strip():
                raise Unavailable("missing_or_ambiguous_verse")
            index, first, last, passage = matches[0]
            if first < low or last > high:
                raise Unavailable("grouped_range_required")
            if index not in used:
                used.add(index)
                spans.append({"start":index,"end":index,"chapter":chapter,
                              "first_verse":first,"last_verse":last,"text":passage})
    return result(record, source_id, spans, manifest)

def perform(operation, manifest, corpus, request):
    if request.get("revision") != manifest["revision"]:
        raise Unavailable("stale_revision")
    if operation == "cbc-get-cuv-passage":
        return scripture(manifest, corpus, request)
    return knowledge(operation, manifest, corpus, request)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=["cbc-find-knowledge","cbc-read-knowledge-section","cbc-get-cuv-passage"])
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    request_json = sys.stdin.read(32769)
    if args.self_test:
        assert len(manifest["sources"]) == 17
        assert sum(r["class"] == "cuv" for r in manifest["sources"].values()) == 2
        assert len(manifest["books"]) == 66
        if not request_json.strip():
            print(json.dumps({"status":"ok","check":"source_manifest"}))
            return
    # The configured host supplies the envelope. Installed tests must prove this
    # path excludes user-controlled overrides of the calling context.
    try:
        request = json.loads(request_json)
        corpus = ROOT / ".fixture-no-corpus" if args.self_test else ROOT / "tools" / "corpus"
        response = perform(args.operation, manifest, corpus, request)
    except Unavailable as exc:
        response = {"status":"unavailable","reason":str(exc)}
    except (TypeError, ValueError, KeyError, UnicodeError):
        response = {"status":"unavailable","reason":"invalid_request_or_source"}
    print(json.dumps(response, ensure_ascii=True, sort_keys=True))

if __name__ == "__main__":
    main()
