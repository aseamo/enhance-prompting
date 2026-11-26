#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
TARGET_FILE="$HOME/.gemini/config/AGENTS.md"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      TARGET_FILE="${2:-}"
      if [[ -z "$TARGET_FILE" ]]; then
        echo "Error: --target requires a file path" >&2
        exit 1
      fi
      shift 2
      ;;
    -h|--help)
      echo "Usage: $0 [--target <path/to/AGENTS.md>]"
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      exit 1
      ;;
  esac
done

mkdir -p "$(dirname "$TARGET_FILE")"

if [[ -f "$TARGET_FILE" ]]; then
  cp "$TARGET_FILE" "$TARGET_FILE.bak"
  echo "Backed up existing AGENTS.md to $TARGET_FILE.bak"
fi

cp "$REPO_ROOT/AGENTS.md" "$TARGET_FILE"
echo "Installed Lean-Loop & High-Signal Agent Protocol (v2) to $TARGET_FILE"
