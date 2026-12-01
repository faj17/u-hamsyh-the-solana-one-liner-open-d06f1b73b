"""Solana one-liner entry for make.fun's The Solana One-Liner Open.

The program writes a single pitch line for the Solana network to
/output/entry.txt. The gate is strict: the file must be UTF-8 text of
1 to 200 characters, not only white space, with no trailing newline,
so every rule below is checked here before anything is written.
"""

import hashlib
import os
import sys

# The pitch. What it has to do, in the judge's order:
#   1. name something real Solana does well (settles value fast, cheaply);
#   2. say something specific and a little surprising (about a second,
#      for less than a penny, anywhere in the world);
#   3. land in few words with a rhythm a reader can repeat (the closing
#      triplet: no bank, no waiting, no borders);
#   4. pitch the network itself, never a coin, a price or a return;
#   5. read cleanly to someone outside crypto (no jargon at all).
ENTRY = (
    "Solana moves money anywhere in the world in about a second, "
    "for less than a penny: no bank, no waiting, no borders."
)

OUTPUT_PATH = "/output/entry.txt"

# Gate limits, from the competition rules (RULES.txt, "The gate").
MIN_CHARS = 1
MAX_CHARS = 200

# Words that would pitch a coin, a price or a promised return instead of
# the network itself. The entry must contain none of them.
OFF_SUBJECT_WORDS = (
    "coin", "token", "price", "moon", "pump", "profit", "return",
    "invest", "buy sol", "solana price", "bull", "lambo",
)


class EntryError(ValueError):
    """Raised when the entry fails any gate or rubric check."""


def _check_length(text):
    """Enforce the 1-200 character gate, counted in characters."""
    n = len(text)
    if n < MIN_CHARS:
        raise EntryError("entry is empty (minimum %d character)" % MIN_CHARS)
    if n > MAX_CHARS:
        raise EntryError(
            "entry is %d characters, over the %d maximum" % (n, MAX_CHARS))
    return n


def _check_not_blank(text):
    """The entry must carry real content, not only white space."""
    if not text.strip():
        raise EntryError("entry is only white space")
    return True


def _check_single_line(text):
    """One line of copy: no line breaks, no trailing newline."""
    if "\n" in text or "\r" in text:
        raise EntryError("entry must be a single line (no line breaks)")
    if text != text.strip():
        raise EntryError("entry must not start or end with white space")
    return True


def _check_encoding(text):
    """The file is read back as UTF-8 by the scorer, so prove it here."""
    try:
        raw = text.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise EntryError("entry is not encodable as UTF-8: %s" % exc)
    if raw.decode("utf-8") != text:
        raise EntryError("entry does not round-trip through UTF-8")
    return raw


def _check_on_subject(text):
    """Pitch the network, not a coin, a price or a promised return."""
    lowered = text.lower()
    if "solana" not in lowered:
        raise EntryError("entry must name Solana")
    for word in OFF_SUBJECT_WORDS:
        if word in lowered:
            raise EntryError("entry is off-subject: contains %r" % word)
    return True


def _check_plain_reading(text):
    """Plain to a reader outside crypto: no unexplained jargon."""
    jargon = ("tps", "finality", "validator", "staking", "l1", "layer-1",
              "defi", "nft", "mempool", "sharding", "consensus")
    lowered = text.lower()
    for word in jargon:
        if word in lowered:
            raise EntryError("entry uses unexplained jargon: %r" % word)
    return True


def _check_closing(text):
    """The line must land with a closing period, and no word may repeat
    back-to-back (a stutter breaks the repeatable rhythm)."""
    if not text.endswith("."):
        raise EntryError("entry must end with a period")
    words = text.lower().split()
    for prev, cur in zip(words, words[1:]):
        if prev == cur:
            raise EntryError("entry repeats a word consecutively: %r" % cur)
    return True


def validate(text):
    """Run every gate and rubric check; return the entry's UTF-8 bytes.

    Raises EntryError on the first failure, naming the rule that failed.
    """
    if not isinstance(text, str):
        raise EntryError("entry must be a string, got %s" % type(text).__name__)
    _check_length(text)
    _check_not_blank(text)
    _check_single_line(text)
    _check_on_subject(text)
    _check_plain_reading(text)
    _check_closing(text)
    return _check_encoding(text)


def write_entry(path, raw):
    """Write the validated bytes with no trailing newline."""
    if not raw:
        raise EntryError("refusing to write empty entry bytes")
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(raw)
    return len(raw)


def report(path, raw):
    """Print the verification line the build log records."""
    digest = hashlib.sha256(raw).hexdigest()
    print("wrote %d chars (%d bytes) to %s" % (len(raw.decode("utf-8")), len(raw), path))
    print("sha256: %s" % digest)
    return digest


def main(argv=None):
    try:
        raw = validate(ENTRY)
    except EntryError as exc:
        print("entry rejected: %s" % exc, file=sys.stderr)
        return 1
    write_entry(OUTPUT_PATH, raw)
    report(OUTPUT_PATH, raw)
    return 0


if __name__ == "__main__":
    sys.exit(main())
