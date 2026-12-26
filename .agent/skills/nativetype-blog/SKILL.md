---
name: nativetype-blog
description: >-
  End-to-end workflow for writing and updating Nativetype blog posts, generating
  minimalist 1920x1080 thumbnails into images/, and updating frontmatter thumbnail
  links to https://nativetype.com/blog/images/<filename>. Use whenever the user
  asks to write a new blog post, edit/update an existing post, or create/replace a
  blog thumbnail in this project.
---

# Nativetype Blog Workflow

Use this skill for every blog post and thumbnail created or updated in this workspace.

## Project Conventions

- **Posts:** Saved as `<Title>.md` in the workspace root (no `# H1` in body; start at `##`).
- **Images & Thumbnails:** Save every image inside `images/` at the workspace root (`images/<slug>-thumbnail.jpg`), never loose in the root folder.
- **Thumbnail URL format:** Always set frontmatter `thumbnail` to:
  ```yaml
  thumbnail: "https://nativetype.com/blog/images/<filename>"
  ```
- **Categories:** Use a subset of `["scripts", "learning", "tech", "community"]`.
- **CTA buttons:** Match existing Nativetype markup (`class="btn-p"` primary, `class="btn-s"` secondary):
  ```html
  <a href="https://nativetype.com/..." class="btn-p" target="_blank">
    <button>Clear Action Label</button>
  </a>
  ```

## End-to-End Steps

### 1. Study Live `nativetype.com` First
Before drafting, verify which pages and tools actually exist for the topic (e.g., `/characters/<lang>`, `/keyboard/<lang>`, `/typing/<lang>`, `/test/<lang>`, `/editor/<lang>`, `/tools/...`). Never reference or link unverified tools, voice-typing pages, or games that do not support the language.

### 2. Draft the Post
Copy the structure from [post-template.md](./resources/post-template.md) and apply the companion workspace skills:
- `../copywriting/SKILL.md` — clear value proposition, benefits first, strong `you`/`your` focus, action-driven CTAs.
- `../blog-writing/SKILL.md` — cold open, curiosity gap, concrete abstractions, varied section lengths, no fabricated experiences or fake stats.

Fill all 7 required YAML frontmatter keys (`title`, `date`, `last_modified_at`, `excerpt`, `categories`, `published`, `thumbnail`).

### 3. Polish with `stop-slop` and Run the Audit Script
Apply `../stop-slop/SKILL.md`, then run:

```bash
python3 .agent/skills/nativetype-blog/scripts/audit_post.py "<Post Title>.md"
```

Fix every flagged error (missing frontmatter keys, broken `images/` thumbnail match, H1/skipped headings, em dashes, banned phrases, `-ly` words, fillers, lazy extremes, Wh-/`So,`/`Look,` starters, passive voice, binary contrasts) until the script exits `0` (`PASS`).

### 4. Create the Minimalist `1920×1080` Thumbnail
Apply `../viral-hooks/SKILL.md` and `../typography/SKILL.md`, starting from [thumbnail-template.html](./resources/thumbnail-template.html).

Keep the strict 5-element Nativetype brand style (no frosted cards, pills, proof strips, gradients, photos, or URLs):
1. **Flat solid jewel-tone background** (`--bg-color`), unique per language (e.g. deep forest green `#18270D` for Limbu, burgundy `#5A062E` for Nepali, monastery maroon `#3A0C14` for Tibetan; pick a rich deep tone for new languages).
2. **Subtle geometric edge motifs** (`--motif-color`, `--motif-opacity: 0.14`) cropped softly at the far left and right edges, using `viewBox="-80 -80 560 560"` so tips never clip.
3. **Giant centered native script** (e.g. `བོད་ཡིག` in an authentic local Unicode font such as `Noto Serif Tibetan`).
4. **Single centered English hook line** (short, outcome + specific payoff, optional `--accent-color: #F5C451` highlight on the key phrase).
5. **Bottom-center tilted (`-6deg`) mechanical keyboard** peeking from the bottom edge.

Copy `resources/thumbnail-template.html` to a scratch folder, customize the `:root` variables, font `@font-face` (if changing script), script text, hook line, and motifs, then render directly into `images/`:

```bash
bash .agent/skills/nativetype-blog/scripts/render_thumbnail.sh \
  <scratch/thumbnail.html> \
  images/<slug>-thumbnail.jpg \
  <scratch/thumbnail_card_preview.jpg>
```

*(Note: on macOS, headless Chrome needs to run outside the sandbox if the sandbox blocks Chrome's profile container; `sips` conversion runs inside the sandbox.)*

### 5. Visually Verify the Thumbnail
Inspect both `images/<slug>-thumbnail.jpg` (at high resolution) and the `380px` card preview to confirm:
- Exact `1920 × 1080` JPEG dimensions with no borders or scrollbars.
- Zero glyph clipping or overlap (watch tall vowel marks above/below Indic and Tibetan scripts).
- Crisp contrast and instant readability at `380px` blog-card width.
- Clean breathing room around the text and bottom keyboard.

### 6. Update Frontmatter Thumbnail Link (New & Updated Thumbnails)
Whenever you create **or replace** a thumbnail:
1. Ensure the final image lives at `images/<filename>` (remove any old/stray image files left in the workspace root).
2. Update the post's frontmatter `thumbnail` to `https://nativetype.com/blog/images/<filename>`.
3. Update `last_modified_at` to today's date (`YYYY-MM-DD`).
4. Re-run `audit_post.py` as the final check:
   ```bash
   python3 .agent/skills/nativetype-blog/scripts/audit_post.py "<Post Title>.md"
   ```
   Confirm exit code `0` (`PASS`) and that the thumbnail check confirms `images/<filename>` exists on disk.
