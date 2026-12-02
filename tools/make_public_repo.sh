#!/usr/bin/env bash
# Build the public final-product repo (#190; scope in memory/09, Nov 30).
# Usage:  tools/make_public_repo.sh [OUT_DIR]          -> builds + checks a local copy only
#         tools/make_public_repo.sh [OUT_DIR] --push   -> also creates the public GitHub repo and pushes
# Run from the root of the working repo, on an up-to-date main.
set -euo pipefail
OUT="${1:-../ai-adoption-index-final}"
PUSH="${2:-}"
NAME="ai-adoption-index-final"
[ -e "$OUT" ] && { echo "Remove $OUT first"; exit 1; }
mkdir -p "$OUT"

IN=(
  src tests skills requirements.txt .streamlit .env.example .gitignore
  .github/workflows/pr-checks.yml
  data/processed data/interim
  README.md docs/user_guide.md docs/img
  docs/tp3/responsible_ai.md docs/tp3/evaluation_section.md docs/tp3/how_we_worked.md docs/tp3/poster_pitch_qa.md
  docs/part6-agent
  docs/part2-taxonomy/sec_test_run_taxonomy_v0_DRAFT.md
  docs/part3-metrics/evaluation_plan.md
  docs/part3-metrics/check3_results.md docs/part3-metrics/check4_results.md docs/part3-metrics/check5_rerun.md
  docs/part3-metrics/check6_results.md docs/part3-metrics/guardrail_redteam_v0.md
  docs/part3-metrics/adjudication/consensus_labels.csv docs/part3-metrics/adjudication/labels_v0_plus_consensus.csv
  docs/part3-metrics/labeling_round_3/results_round3.md
)
for p in "${IN[@]}"; do
  [ -e "$p" ] || { echo "MISSING: $p"; exit 1; }
  # only files tracked by git (never local raw data, caches or .env)
  git ls-files -z -- "$p" | while IFS= read -r -d '' f; do
    mkdir -p "$OUT/$(dirname "$f")"; cp -p "$f" "$OUT/$f"
  done
done

# README: drop the team-only section, point to the working repo for history
python3 - "$OUT/README.md" <<'PY'
import sys,re
p=sys.argv[1]; s=open(p).read()
i=s.find('### Working on this repo (team)')
if i!=-1: s=s[:i].rstrip()+'\n'
s=s.replace('### Where things live','### Where things live\nFull project history (meetings, decisions, labeling rounds): the working repo [MehulPardeshi/ai-adoption-index](https://github.com/MehulPardeshi/ai-adoption-index).\n',1)
# remove table rows that point to folders not in this repo
keep=[]
for line in s.splitlines():
    if line.startswith('| [`') and any(x in line for x in ['memory/','meetings/','team/','docs/tp1/','docs/reviews/','docs/part1.5','docs/part4-index','docs/part5-dashboard']):
        continue
    keep.append(line)
s='\n'.join(keep)+'\n'
def rep(a,b):
    global s
    assert a in s, a
    s=s.replace(a,b)
rep('git clone https://github.com/MehulPardeshi/ai-adoption-index.git\ncd ai-adoption-index\n','git clone https://github.com/MehulPardeshi/ai-adoption-index-final.git\ncd ai-adoption-index-final\n')
s=re.sub(r'git config core\.hooksPath[^\n]*\n','',s)
i=s.index('### Common commands'); j=s.index('\n',i)+1
s=s[:j]+'Commands that rebuild the agreed labels, run check 3 or make labeling workbooks need the raters\' files, which are only in the [working repo](https://github.com/MehulPardeshi/ai-adoption-index).\n\n'+s[j:]
open(p,'w').write(s)
PY

# Pitch sheet: drop the team's private prep for the client call. Remove teammates' emails.
python3 - "$OUT" <<'PY'
import sys,os,re
root=sys.argv[1]; p=os.path.join(root,'docs/tp3/poster_pitch_qa.md'); s=open(p).read()
i=s.index("## Julie's handover Zoom"); open(p,'w').write(s[:i].rstrip()+'\n')
for f in ['src/edgar/download_sec_filings.py','src/edgar/fetch_filings_shu.py','data/processed/sec/run_info.json']:
    q=os.path.join(root,f); t=open(q).read()
    t2=re.sub(r'(Yen-Chu Chen )?(yenchuc2|shup)@andrew\.cmu\.edu','your-email@example.edu',t); assert t2!=t,f
    open(q,'w').write(t2)
PY

# Links to files that stay in the working repo: point them at it on GitHub
python3 - "$OUT" <<'PY'
import sys,os,re
root=os.path.abspath(sys.argv[1]); base='https://github.com/MehulPardeshi/ai-adoption-index/blob/main/'; n=0
for d,_,fs in os.walk(root):
    for f in fs:
        if not f.endswith('.md'): continue
        p=os.path.join(d,f); s=open(p,encoding='utf-8').read()
        def fix(m):
            global n
            t,anchor=m.group(1),m.group(2) or ''
            if re.match(r'[a-z]+:',t) or os.path.exists(os.path.normpath(os.path.join(d,t))): return m.group(0)
            rel=os.path.relpath(os.path.normpath(os.path.join(d,t)),root)
            if rel.startswith('..'): return m.group(0)
            n+=1; return '](' + base + rel + anchor + ')'
        s2=re.sub(r'\]\(([^)#\s]+)(#[^)]*)?\)',fix,s)
        if s2!=s: open(p,'w',encoding='utf-8').write(s2)
print(f'{n} links now point to the working repo')
PY
# Safety: nothing secret or private
if grep -rIl -E "zoom\.us|[Pp]asscode|DEEPSEEK_API_KEY=sk|@wm\.edu" "$OUT" ; then echo "^ check these files before publishing"; fi
echo "Built $OUT ($(find "$OUT" -type f | wc -l | tr -d ' ') files, $(du -sh "$OUT" | cut -f1))"

if [ "$PUSH" = "--push" ]; then
  GN="$(git config user.name)"; GE="$(git config user.email)"
  cd "$OUT"
  git init -q -b main && git config user.name "$GN" && git config user.email "$GE" && git add -A -f && git commit -qm "AI Adoption Index: final product (CMU 95-891 Team 5, Fall 2026)"
  gh repo create "$NAME" --public --source . --push --description "How much large U.S. financial firms actually use AI, from their SEC filings: agent + human review + dashboard"
  echo "Next: gh api -X PUT repos/MehulPardeshi/$NAME/collaborators/<dr-chung-username>   (note: gives write access on a personal repo)"
fi
