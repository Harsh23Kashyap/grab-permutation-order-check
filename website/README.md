# website

Static Vite and TypeScript site for this study: the question, the paper's result, our 7-seed result with its interval, and a seed bench with export.

```
npm ci
npm run build      # projects data from ../results into public/data.json, then writes dist/
npm run check      # compares dist/data.json with ../claims.json and ../results
npm run preview    # 127.0.0.1 only
python3 -B tools/check_export.py ../qa/exports/grab-seed-1000-vs-rr.json
```

`SITE_BASE` sets the base path (default `./`). Design notes are in `UI-SPEC.md` and `UNSLOP_REVIEW.md`.
