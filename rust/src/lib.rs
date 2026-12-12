#![forbid(unsafe_code)]

//! Zero-dependency pure-safe-Rust kernel for `eloquence-engine v2.3.0`.
//!
//! Single-pass UTF-8 scalar analysis of global human-facing prose:
//! - Strips YAML frontmatter and fenced Markdown code blocks
//! - Segments Latin, Cyrillic, Arabic, and unspaced CJK (Chinese/Japanese) tokens
//! - Counts headings, bullets, pipe tables, em-dashes, and paragraphs
//! - Computes sentence-length mean, standard deviation (burstiness), and monotone streaks
//! - Detects multilingual AI-slop, bureaucratic jargon/calques, and phonotactic/repetition clashes

const AI_SLOP_MARKERS: &[&str] = &[
    "certainly!",
    "great question!",
    "let's dive in",
    "let us dive in",
    "in today's fast-paced world",
    "delve",
    "tapestry",
    "testament to",
    "game-changer",
    "game changer",
    "i hope this helps",
    "feel free to ask",
    "it's not just",
    "it is not just",
    "en resumen, cabe destacar",
    "en el mundo actual tan acelerado",
    "il convient de noter que",
    "dans le monde actuel en pleine évolution",
    "es ist wichtig zu beachten, dass",
    "in der heutigen schnelllebigen welt",
    "vale ressaltar que",
    "у сучасному швидкоплинному світі",
    "варто зазначити, що",
    "відіграє ключову роль",
    "сподіваюся, це допоможе",
    "це не просто",
];

const BUREAUCRATIC_JARGON_MARKERS: &[&str] = &[
    "serves as",
    "stands as",
    "functions as",
    "utilize",
    "leverage",
    "synergy",
    "paradigm shift",
    "in order to",
    "at the end of the day",
    "sirve como",
    "actúa como",
    "sert de",
    "dient als",
    "приймати участь",
    "приймає участь",
    "приймають участь",
    "на протязі",
    "являється",
    "являються",
    "по крайній мірі",
    "в зв'язку з тим",
    "в зв’язку з тим",
    "діючий",
    "існуючий",
    "працюючий",
    "виконуючий",
    "більш детальніше",
    "самий кращий",
];

const ABSTRACT_SUFFIXES: &[&str] = &[
    "ість",
    "ння",
    "tion",
    "ment",
    "ness",
    "ity",
    "ción",
    "sión",
    "ung",
    "keit",
    "heit",
];

#[derive(Debug, Default, PartialEq)]
pub struct ProseMetrics {
    pub script_family: &'static str,
    pub chars: usize,
    pub bytes: usize,
    pub words: usize,
    pub cjk_chars: usize,
    pub sentences: usize,
    pub paragraphs: usize,
    pub headings: usize,
    pub bullets: usize,
    pub tables: usize,
    pub code_blocks: usize,
    pub em_dashes: usize,
    pub sentence_words_mean: f64,
    pub sentence_words_stddev: f64,
    pub sentence_words_min: usize,
    pub sentence_words_max: usize,
    pub monotone_streak_max: usize,
    pub first_sentence_words: usize,
    pub long_paragraphs: usize,
    pub heading_jumps: usize,
    pub ai_slop_hits: usize,
    pub bureaucratic_jargon_hits: usize,
    pub euphony_clashes: usize,
    pub abstract_noun_hits: usize,
    pub concrete_markers: usize,
    pub genitive_chains: usize,
    pub verbless_dash_clauses: usize,
}

fn is_cjk_char(c: char) -> bool {
    let u = c as u32;
    (0x4E00..=0x9FFF).contains(&u)
        || (0x3400..=0x4DBF).contains(&u)
        || (0x3040..=0x309F).contains(&u)
        || (0x30A0..=0x30FF).contains(&u)
}

fn is_arabic_char(c: char) -> bool {
    let u = c as u32;
    (0x0600..=0x06FF).contains(&u) || (0x0750..=0x077F).contains(&u)
}

fn is_cyrillic_char(c: char) -> bool {
    let u = c as u32;
    (0x0400..=0x04FF).contains(&u)
}

fn is_vowel_char(c: char) -> bool {
    matches!(
        c,
        'а' | 'е' | 'є' | 'и' | 'і' | 'ї' | 'о' | 'у' | 'ю' | 'я'
            | 'А' | 'Е' | 'Є' | 'И' | 'І' | 'Ї' | 'О' | 'У' | 'Ю' | 'Я'
            | 'a' | 'e' | 'i' | 'o' | 'u' | 'y'
            | 'A' | 'E' | 'I' | 'O' | 'U' | 'Y'
    )
}

fn is_consonant_char(c: char) -> bool {
    c.is_alphabetic() && !is_vowel_char(c) && !is_cjk_char(c)
}

fn is_table_separator(trimmed: &str) -> bool {
    trimmed.starts_with('|')
        && trimmed.contains("---")
        && trimmed
            .chars()
            .all(|c| matches!(c, '|' | '-' | ':' | ' ' | '\t'))
}

fn strip_frontmatter_and_code(input: &str) -> (String, usize, usize, usize, usize, usize) {
    let mut text = input;
    if let Some(rest) = text.strip_prefix("---\n") {
        if let Some(end_idx) = rest.find("\n---\n") {
            text = &rest[end_idx + 5..];
        } else if let Some(end_idx) = rest.find("\n---") {
            text = &rest[end_idx + 4..];
        }
    }

    let mut prose = String::with_capacity(text.len());
    let mut in_code = false;
    let mut code_blocks = 0usize;
    let mut headings = 0usize;
    let mut bullets = 0usize;
    let mut tables = 0usize;
    let mut heading_jumps = 0usize;
    let mut prev_heading_level = 0usize;

    for raw_line in text.lines() {
        let trimmed = raw_line.trim_start();
        if trimmed.starts_with("```") {
            if !in_code {
                code_blocks += 1;
            }
            in_code = !in_code;
            prose.push('\n');
            continue;
        }
        if in_code {
            continue;
        }

        if is_table_separator(trimmed.trim_end()) {
            tables += 1;
            continue;
        }

        if trimmed.starts_with('#') {
            let level = trimmed.chars().take_while(|&c| c == '#').count();
            if (1..=6).contains(&level) && trimmed.chars().nth(level) == Some(' ') {
                headings += 1;
                if prev_heading_level > 0 && level > prev_heading_level + 1 {
                    heading_jumps += 1;
                }
                prev_heading_level = level;
                prose.push_str(trimmed[level..].trim());
                prose.push('\n');
                continue;
            }
        }

        if trimmed.starts_with("- ") || trimmed.starts_with("* ") {
            bullets += 1;
            prose.push_str(&trimmed[2..]);
            prose.push('\n');
            continue;
        }

        prose.push_str(raw_line);
        prose.push('\n');
    }

    (prose, code_blocks, headings, bullets, tables, heading_jumps)
}

fn is_boundary_char(c: Option<char>) -> bool {
    match c {
        None => true,
        Some(ch) => !ch.is_alphanumeric() && ch != '_',
    }
}

fn count_substring_hits(lowered: &str, markers: &[&str]) -> usize {
    let mut total = 0usize;
    for marker in markers {
        let mut start = 0usize;
        while let Some(pos) = lowered[start..].find(marker) {
            let abs_start = start + pos;
            let abs_end = abs_start + marker.len();
            let prev_c = lowered[..abs_start].chars().next_back();
            let next_c = lowered[abs_end..].chars().next();
            if is_boundary_char(prev_c) && is_boundary_char(next_c) {
                total += 1;
            }
            start = abs_end;
        }
    }
    total
}

fn is_word_char(c: char) -> bool {
    !is_cjk_char(c) && (c.is_alphanumeric() || c == '_' || c == '\'' || c == '’' || c == '-')
}

fn is_sentence_end(c: char) -> bool {
    matches!(c, '.' | '!' | '?' | '。' | '！' | '？' | '؟')
}

pub fn analyze_prose(input: &str) -> ProseMetrics {
    let (prose, code_blocks, headings, bullets, tables, heading_jumps) =
        strip_frontmatter_and_code(input);
    let chars = prose.chars().count();
    let bytes = prose.len();
    let em_dashes = prose.matches('—').count();

    let mut paragraphs = 0usize;
    let mut long_paragraphs = 0usize;
    for block in prose.split("\n\n") {
        let trimmed = block.trim();
        if trimmed.is_empty() {
            continue;
        }
        paragraphs += 1;
        let block_cjk = trimmed.chars().filter(|&c| is_cjk_char(c)).count();
        let p_words = trimmed.split_whitespace().count() + block_cjk;
        if p_words > 95 {
            long_paragraphs += 1;
        }
    }

    let mut sentence_lengths: Vec<usize> = Vec::new();
    let mut cur_sentence_words = 0usize;
    let mut words_vec: Vec<String> = Vec::new();
    let mut cur_word = String::new();
    let mut abstract_noun_hits = 0usize;
    let mut concrete_markers = 0usize;
    let mut cjk_chars = 0usize;
    let mut latin_chars = 0usize;
    let mut cyrillic_chars = 0usize;
    let mut arabic_chars = 0usize;

    for ch in prose.chars() {
        if is_cjk_char(ch) {
            if !cur_word.is_empty() {
                let w_clean = cur_word.trim_matches(|c: char| c == '\'' || c == '’' || c == '-');
                if !w_clean.is_empty() {
                    cur_sentence_words += 1;
                    words_vec.push(w_clean.to_lowercase());
                }
                cur_word.clear();
            }
            cjk_chars += 1;
            cur_sentence_words += 1;
            words_vec.push(ch.to_string());
            continue;
        }
        if is_cyrillic_char(ch) {
            cyrillic_chars += 1;
        } else if is_arabic_char(ch) {
            arabic_chars += 1;
        } else if ch.is_ascii_alphabetic() {
            latin_chars += 1;
        }

        if is_word_char(ch) {
            cur_word.push(ch);
        } else {
            if !cur_word.is_empty() {
                let w_clean = cur_word.trim_matches(|c: char| c == '\'' || c == '’' || c == '-');
                if !w_clean.is_empty() {
                    cur_sentence_words += 1;
                    let w_low = w_clean.to_lowercase();
                    if w_clean.chars().any(|c| c.is_ascii_digit()) {
                        concrete_markers += 1;
                    }
                    if ABSTRACT_SUFFIXES
                        .iter()
                        .any(|suf| w_low.len() > suf.len() + 2 && w_low.ends_with(suf))
                    {
                        abstract_noun_hits += 1;
                    }
                    words_vec.push(w_low);
                }
                cur_word.clear();
            }
            if is_sentence_end(ch) && cur_sentence_words > 0 {
                sentence_lengths.push(cur_sentence_words);
                cur_sentence_words = 0;
            }
        }
    }
    if !cur_word.is_empty() {
        let w_clean = cur_word.trim_matches(|c: char| c == '\'' || c == '’' || c == '-');
        if !w_clean.is_empty() {
            cur_sentence_words += 1;
            let w_low = w_clean.to_lowercase();
            if w_clean.chars().any(|c| c.is_ascii_digit()) {
                concrete_markers += 1;
            }
            if ABSTRACT_SUFFIXES
                .iter()
                .any(|suf| w_low.len() > suf.len() + 2 && w_low.ends_with(suf))
            {
                abstract_noun_hits += 1;
            }
            words_vec.push(w_low);
        }
    }
    if cur_sentence_words > 0 {
        sentence_lengths.push(cur_sentence_words);
    }

    let script_family = if cjk_chars > latin_chars && cjk_chars > cyrillic_chars {
        "cjk"
    } else if arabic_chars > latin_chars && arabic_chars > cyrillic_chars {
        "arabic"
    } else if cyrillic_chars > 0 && latin_chars > 0 && cyrillic_chars.min(latin_chars) * 4 > cyrillic_chars.max(latin_chars) {
        "mixed"
    } else if cyrillic_chars > latin_chars {
        "cyrillic"
    } else if latin_chars > 0 {
        "latin"
    } else {
        "empty"
    };

    let words = words_vec.len();
    let sentences = sentence_lengths.len();
    let first_sentence_words = sentence_lengths.first().copied().unwrap_or(0);
    let sentence_words_min = sentence_lengths.iter().copied().min().unwrap_or(0);
    let sentence_words_max = sentence_lengths.iter().copied().max().unwrap_or(0);
    let sentence_words_mean = if sentences > 0 {
        sentence_lengths.iter().sum::<usize>() as f64 / sentences as f64
    } else {
        0.0
    };
    let sentence_words_stddev = if sentences >= 2 {
        let var = sentence_lengths
            .iter()
            .map(|&x| {
                let d = x as f64 - sentence_words_mean;
                d * d
            })
            .sum::<f64>()
            / sentences as f64;
        var.sqrt()
    } else {
        0.0
    };

    let mut monotone_streak_max = if sentences > 0 { 1 } else { 0 };
    let mut cur_streak = if sentences > 0 { 1 } else { 0 };
    for pair in sentence_lengths.windows(2) {
        if pair[0].abs_diff(pair[1]) <= 3 {
            cur_streak += 1;
            if cur_streak > monotone_streak_max {
                monotone_streak_max = cur_streak;
            }
        } else {
            cur_streak = 1;
        }
    }

    let mut euphony_clashes = 0usize;
    for pair in words_vec.windows(2) {
        if pair[0].len() > 1 && pair[0] == pair[1] {
            euphony_clashes += 1;
        }
    }
    if words_vec.len() >= 3 {
        for win in words_vec.windows(3) {
            let prev = &win[0];
            let mid = &win[1];
            let next = &win[2];
            if let (Some(pl), Some(nf)) = (prev.chars().last(), next.chars().next()) {
                if (mid == "у" || mid == "і") && is_vowel_char(pl) && is_vowel_char(nf) {
                    euphony_clashes += 1;
                } else if mid == "в" && is_consonant_char(pl) && is_consonant_char(nf) {
                    euphony_clashes += 1;
                }
            }
        }
    }

    let lowered_prose = prose.to_lowercase();
    let ai_slop_hits = count_substring_hits(&lowered_prose, AI_SLOP_MARKERS);
    let bureaucratic_jargon_hits = count_substring_hits(&lowered_prose, BUREAUCRATIC_JARGON_MARKERS);

    let mut genitive_chains = 0usize;
    let mut gen_run = 0usize;
    for w in &words_vec {
        let is_gen = w.chars().count() >= 5
            && [
                "ості", "ення", "ання", "іння", "уття", "ої", "ього", "ого", "их", "іх", "ів",
                "їв", "ції", "зії", "сії",
            ]
            .iter()
            .any(|s| w.ends_with(s));
        if is_gen {
            gen_run += 1;
        } else {
            if gen_run >= 4 {
                genitive_chains += 1;
            }
            gen_run = 0;
        }
    }
    if gen_run >= 4 {
        genitive_chains += 1;
    }

    let mut verbless_dash_clauses = 0usize;
    for sent in prose.split(['.', '!', '?']) {
        let s = sent.trim();
        if s.contains('—') {
            let low = s.to_lowercase();
            if (low.starts_with("з ")
                || low.starts_with("у ")
                || low.starts_with("в ")
                || low.starts_with("протягом "))
                && low.chars().any(|c| c.is_ascii_digit())
            {
                verbless_dash_clauses += 1;
            }
        }
    }

    ProseMetrics {
        script_family,
        chars,
        bytes,
        words,
        cjk_chars,
        sentences,
        paragraphs,
        headings,
        bullets,
        tables,
        code_blocks,
        em_dashes,
        sentence_words_mean: (sentence_words_mean * 1000.0).round() / 1000.0,
        sentence_words_stddev: (sentence_words_stddev * 1000.0).round() / 1000.0,
        sentence_words_min,
        sentence_words_max,
        monotone_streak_max,
        first_sentence_words,
        long_paragraphs,
        heading_jumps,
        ai_slop_hits,
        bureaucratic_jargon_hits,
        euphony_clashes,
        abstract_noun_hits,
        concrete_markers,
        genitive_chains,
        verbless_dash_clauses,
    }
}

pub fn analyze_prose_json(input: &str) -> String {
    let m = analyze_prose(input);
    format!(
        "{{\"backend\":\"rust\",\"script_family\":\"{}\",\"chars\":{},\"bytes\":{},\"words\":{},\"cjk_chars\":{},\"sentences\":{},\"paragraphs\":{},\"headings\":{},\"bullets\":{},\"tables\":{},\"code_blocks\":{},\"em_dashes\":{},\"sentence_words_mean\":{:.3},\"sentence_words_stddev\":{:.3},\"sentence_words_min\":{},\"sentence_words_max\":{},\"monotone_streak_max\":{},\"first_sentence_words\":{},\"long_paragraphs\":{},\"heading_jumps\":{},\"ai_slop_hits\":{},\"bureaucratic_jargon_hits\":{},\"euphony_clashes\":{},\"abstract_noun_hits\":{},\"concrete_markers\":{},\"genitive_chains\":{},\"verbless_dash_clauses\":{}}}",
        m.script_family,
        m.chars,
        m.bytes,
        m.words,
        m.cjk_chars,
        m.sentences,
        m.paragraphs,
        m.headings,
        m.bullets,
        m.tables,
        m.code_blocks,
        m.em_dashes,
        m.sentence_words_mean,
        m.sentence_words_stddev,
        m.sentence_words_min,
        m.sentence_words_max,
        m.monotone_streak_max,
        m.first_sentence_words,
        m.long_paragraphs,
        m.heading_jumps,
        m.ai_slop_hits,
        m.bureaucratic_jargon_hits,
        m.euphony_clashes,
        m.abstract_noun_hits,
        m.concrete_markers,
        m.genitive_chains,
        m.verbless_dash_clauses,
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_multilingual_tables_and_cjk() {
        let sample = "---\ntitle: Demo\n---\n\n# Heading\n\n| A | B |\n|---|---|\n| 1 | 2 |\n\nLet's dive in. Short punch. Now a much longer analytical sentence with 14 words total.\n\n```python\nprint('delve')\n```\n\nThis serves as a test.";
        let m = analyze_prose(sample);
        assert_eq!(m.headings, 1);
        assert_eq!(m.tables, 1);
        assert_eq!(m.code_blocks, 1);
        assert_eq!(m.ai_slop_hits, 1);
        assert_eq!(m.bureaucratic_jargon_hits, 1);

        let cjk = "データベースの障害が復旧しました。遅延は低下しました。";
        let mc = analyze_prose(cjk);
        assert_eq!(mc.script_family, "cjk");
        assert!(mc.cjk_chars >= 20);
        assert_eq!(mc.sentences, 2);
    }
}
