# Sourced by the hooks: find Python 3 and run the guard. No Python means no commit.
cd "$(git rev-parse --show-toplevel)" || exit 1
for py in python3 python py; do
  if "$py" -c 'import sys; sys.exit(sys.version_info < (3, 9))' >/dev/null 2>&1; then
    exec "$py" _tools/guard.py "$@"
  fi
done
echo "BLOCKED: Python 3.9 or later was not found, so the guard could not run."
exit 1
