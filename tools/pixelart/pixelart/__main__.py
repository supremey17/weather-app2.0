import argparse
import sys

from .build import build, check


def main() -> int:
    parser = argparse.ArgumentParser(prog="python3 -m pixelart", description=__doc__)
    parser.add_argument("command", choices=["build", "check"], help="build: write assets. check: verify they're current.")
    args = parser.parse_args()
    return build() if args.command == "build" else check()


if __name__ == "__main__":
    sys.exit(main())
