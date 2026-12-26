import re

MASK_PATTERNS = [
    (r"AIza[0-9A-Za-z_-]{20,}", "[MASKED_API_KEY]"),
    (r"sk-[0-9A-Za-z_-]{20,}", "[MASKED_API_KEY]"),
    (
        r"(?i)(API_KEY|SECRET_KEY|ACCESS_TOKEN|TOKEN|PASSWORD)\s*=\s*['\"]?[^\s'\"]+['\"]?",
        r"\1=[MASKED]",
    ),
    (r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[MASKED_EMAIL]"),
]


def _strip_code_fences(text):
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    return cleaned


def mask_sensitive_info(text):
    masked = text
    total_masked = 0
    for pattern, replacement in MASK_PATTERNS:
        masked, count = re.subn(pattern, replacement, masked)
        total_masked += count
    return masked, total_masked


def truncate_diff(diff, max_files=10, max_lines=200):
    chunks = re.split(r"(?=^diff --git )", diff, flags=re.MULTILINE)
    file_chunks = [c for c in chunks if c.strip()]
    original_files = len(file_chunks)
    original_lines = len(diff.splitlines())

    kept_chunks = file_chunks[:max_files]
    limited_text = "".join(kept_chunks)
    lines = limited_text.splitlines()
    truncated_lines = len(lines) > max_lines
    if truncated_lines:
        lines = lines[:max_lines]

    truncated_files = original_files > max_files
    result_text = "\n".join(lines)
    if truncated_files or truncated_lines:
        result_text += (
            f"\n... [SAFE-MODE TRUNCATED: "
            f"files {len(kept_chunks)}/{original_files}, "
            f"lines {len(lines)}/{original_lines}]"
        )

    info = {
        "original_files": original_files,
        "kept_files": len(kept_chunks),
        "original_lines": original_lines,
        "kept_lines": len(lines),
        "truncated": truncated_files or truncated_lines,
    }
    return result_text, info


def apply_safe_mode(diff, max_files=10, max_lines=200):
    masked_diff, masked_count = mask_sensitive_info(diff)
    safe_diff, trunc_info = truncate_diff(
        masked_diff, max_files=max_files, max_lines=max_lines
    )
    summary = {
        "masked_count": masked_count,
        **trunc_info,
    }
    return safe_diff, summary


def validate_commit_message(text):
    cleaned = _strip_code_fences(text)
    lines = cleaned.splitlines()
    if not lines:
        return ""

    title = lines[0].strip()
    if len(title) > 72:
        print(f"[WARN] 커밋 제목이 72자를 초과해 후처리했습니다 ({len(title)}자 → 72자)")
        lines[0] = title[:72]
    else:
        lines[0] = title

    return "\n".join(lines).strip()


def validate_pr_draft(title, body):
    title = _strip_code_fences(title).splitlines()[0].strip() if title.strip() else ""
    body = _strip_code_fences(body)

    if len(title) > 80:
        print(f"[WARN] PR 제목이 80자를 초과해 후처리했습니다 ({len(title)}자 → 80자)")
        title = title[:80]

    required_sections = ["## Why", "## What", "## How to Test"]
    present_positions = [body.index(sec) for sec in required_sections if sec in body]
    if present_positions != sorted(present_positions):
        print(
            "[WARN] PR 본문의 섹션 순서가 올바르지 않습니다 "
            "(권장 순서: ## Why → ## What → ## How to Test)."
        )

    for section in required_sections:
        if section not in body:
            print(f"[WARN] PR 본문에 '{section}' 섹션이 누락되었습니다.")
            continue

        sec_pos = body.index(section)
        start = sec_pos + len(section)
        next_positions = [
            body.index(other)
            for other in required_sections
            if other != section and other in body and body.index(other) > sec_pos
        ]
        end = min(next_positions) if next_positions else len(body)
        section_content = body[start:end]
        if not re.search(r"^\s*[-*]\s+", section_content, re.MULTILINE):
            print(f"[WARN] '{section}' 섹션에 불릿(-) 항목이 누락되었습니다.")

    return title, body.strip()
