#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

WITH_SECOND_BRAIN_LOCK=false
INIT_PROJECT_BRAIN=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --with-second-brain-lock)
      WITH_SECOND_BRAIN_LOCK=true
      shift
      ;;
    --init-project-brain)
      INIT_PROJECT_BRAIN="${2:-}"
      if [[ -z "$INIT_PROJECT_BRAIN" ]]; then
        echo "Error: --init-project-brain requires a directory path" >&2
        exit 1
      fi
      shift 2
      ;;
    -h|--help)
      echo "Usage: $0 [--with-second-brain-lock] [--init-project-brain <project_dir>]"
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      exit 1
      ;;
  esac
done

TARGET_DIR="$HOME/.gemini/config"
TARGET_FILE="$TARGET_DIR/AGENTS.md"
mkdir -p "$TARGET_DIR"

if [[ -f "$TARGET_FILE" ]]; then
  cp "$TARGET_FILE" "$TARGET_FILE.bak"
  echo "Backed up existing AGENTS.md to $TARGET_FILE.bak"
fi

if [[ "$WITH_SECOND_BRAIN_LOCK" == "true" ]]; then
  cp "$REPO_ROOT/templates/AGENTS.with-second-brain.md" "$TARGET_FILE"
  echo "Installed protocol to $TARGET_FILE (mode: protocol+second-brain-lock)"
else
  cp "$REPO_ROOT/AGENTS.md" "$TARGET_FILE"
  echo "Installed protocol to $TARGET_FILE (mode: stateless-protocol-only)"
fi

if [[ -n "$INIT_PROJECT_BRAIN" ]]; then
  if [[ ! -d "$INIT_PROJECT_BRAIN" ]]; then
    echo "Error: Project path does not exist: $INIT_PROJECT_BRAIN" >&2
    exit 1
  fi
  MEM_DIR="$INIT_PROJECT_BRAIN/.agents/memory"
  mkdir -p "$MEM_DIR/sessions"
  for name in STATE.md DECISIONS.md LESSONS.md; do
    if [[ ! -f "$MEM_DIR/$name" ]]; then
      cp "$REPO_ROOT/templates/second-brain/$name" "$MEM_DIR/$name"
      echo "Created $MEM_DIR/$name"
    else
      echo "Skipped existing $MEM_DIR/$name"
    fi
  done
fi
