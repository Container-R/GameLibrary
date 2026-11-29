"""Build real small ZIP archives, vary one input at a time, read them back."""
import hashlib
import io
import json
import stat
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

PAYLOAD = {"assets/ambient.txt": b"wind\n" * 32, "tools/verify.sh": b"#!/bin/sh\ntrue\n"}
TIME = (2026, 1, 1, 0, 0, 0)  # ZIP's DOS timestamp, with even seconds.
NAME_ORDER = sorted(PAYLOAD)
SCRIPT = "tools/verify.sh"


def make(order=NAME_ORDER, late=False, executable=True, edit=False, method=ZIP_STORED):
    buf = io.BytesIO()
    with ZipFile(buf, mode="w") as z:
        for name in order:
            when = (2026, 1, 1, 0, 0, 2) if late and name == SCRIPT else TIME
            m = ZipInfo(name, when)
            m.create_system = 3  # Unix, regardless of writer host.
            rights = 0o755 if name == SCRIPT and executable else 0o644
            m.external_attr = (stat.S_IFREG | rights) << 16
            data = b"rain\n" * 32 if edit and name == "assets/ambient.txt" else PAYLOAD[name]
            z.writestr(m, data, compress_type=method, compresslevel=6 if method == ZIP_DEFLATED else None)
    return buf.getvalue()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inspect(data):
    with ZipFile(io.BytesIO(data)) as z:
        members = z.infolist()
        names = [m.filename for m in members]
        assert len(set(names)) == len(names)
        assert z.testzip() is None
        return (names,
                {m.filename: sha(z.read(m)) for m in members},
                {m.filename: {"time": list(m.date_time), "unix_mode": oct(m.external_attr >> 16),
                              "compression": m.compress_type, "offset": m.header_offset}
                 for m in members})


def main():
    cases = {
        "baseline": make(),
        "timestamp_only": make(late=True),
        "order_only": make(order=list(reversed(NAME_ORDER))),
        "mode_only": make(executable=False),
        "compression_only": make(method=ZIP_DEFLATED),
        "payload_changed": make(edit=True),
        "normalized_from_reversed_input": make(order=sorted(reversed(NAME_ORDER))),
    }
    base = cases["baseline"]
    baseline = inspect(base)
    rows = {}
    for key, data in cases.items():
        order, payload, attrs = inspect(data)
        match = payload == baseline[1]
        rows[key] = dict(sha256=sha(data), bytes=len(data), same_member_payload=match,
                         order=order, member_sha256=payload, attrs=attrs,
                         byte_delta_offsets=[i for i, (a, b) in enumerate(zip(base, data)) if a != b]
                         if key in ("timestamp_only", "mode_only") else None)
        assert match == (key != "payload_changed")
        assert (data == base) == (key in ("baseline", "normalized_from_reversed_input"))
        if len(sys.argv) == 2:
            (Path(sys.argv[1]) / (key + ".zip")).write_bytes(data)
    print(json.dumps(rows, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
