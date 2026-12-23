#!/usr/bin/env bash
# Reports which tools this project needs are installed. It changes nothing.
missing=0

check() {
  local name="$1" need="$2"; shift 2
  if command -v "$1" >/dev/null 2>&1; then
    printf 'OK       %-12s %s\n' "$name" "$("$@" </dev/null 2>&1 | head -1)"
  else
    printf '%-8s %-12s\n' "$need" "$name"
    if [ "$need" = "MISSING" ]; then missing=1; fi
  fi
}

check Git MISSING git --version
check "GitHub CLI" MISSING gh --version
check "Python 3.13" MISSING python3.13 --version
check Node MISSING node --version
check npm MISSING npm --version
check Docker MISSING docker --version
check Ollama MISSING ollama --version

if docker info </dev/null >/dev/null 2>&1; then echo "OK       Docker is running"; else echo "ACTION   Open Docker Desktop"; missing=1; fi
if gh auth status </dev/null >/dev/null 2>&1; then echo "OK       Signed in to GitHub"; else echo "ACTION   Run: gh auth login"; missing=1; fi

if [ "$(uname)" = "Darwin" ]; then
  echo "INFO     macOS $(sw_vers -productVersion), $(uname -m), $(($(sysctl -n hw.memsize) / 1073741824)) GB memory"
else
  echo "INFO     $(uname -s) $(uname -m)"
fi
echo "INFO     Free disk: $(df -h "$HOME" | awk 'NR==2 {print $4}')"
exit $missing
