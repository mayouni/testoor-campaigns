//! textwrap compared with its documentation over random inputs: each rule that the documentation states is checked on
//! short texts made of a few letters, spaces, hyphens, line breaks, wide characters and colour codes, with random options.
//! It prints each rule that some input breaks, how often, and the smallest such input.
//!
//!     cargo run -- 100000 20261227        (inputs, seed; textwrap's source is in ../../../work/textwrap)
//!
//! Made for the study: a rule it prints is a place to read, and the campaign's page says what each one was.
use std::collections::BTreeMap;
use std::panic::catch_unwind;
use textwrap::core::display_width;
use textwrap::*;
struct R(u64);
impl R {
    fn n(&mut self, k: usize) -> usize { self.0 ^= self.0 << 13; self.0 ^= self.0 >> 7; self.0 ^= self.0 << 17; (self.0 >> 11) as usize % k }
    fn of<'a>(&mut self, xs: &[&'a str]) -> &'a str { let i = self.n(xs.len()); xs[i] }
    fn text(&mut self, alphabet: &[&str], max: usize) -> String { let k = self.n(max + 1); (0..k).map(|_| self.of(alphabet)).collect() }
}
struct Found(BTreeMap<String, (usize, String, usize)>);
impl Found {
    fn add(&mut self, k: &str, size: usize, msg: String) { let e = self.0.entry(k.into()).or_insert((0, msg.clone(), size)); e.0 += 1; if size < e.2 { e.1 = msg; e.2 = size; } }
}
fn model_dedent(s: &str) -> String {
    // the longest leading whitespace shared by every line that holds something else than whitespace
    let lines: Vec<&str> = s.lines().collect();
    let ws = |l: &str| l[..l.len() - l.trim_start().len()].to_string();
    let mut p: Option<String> = None;
    for l in lines.iter().filter(|l| !l.trim().is_empty()) {
        let w = ws(l);
        p = Some(match p { None => w, Some(q) => q.chars().zip(w.chars()).take_while(|(a, b)| a == b).map(|(a, _)| a).collect() });
    }
    let p = p.unwrap_or_default();
    let mut out = String::new();
    for l in &lines { if !l.trim().is_empty() { out += &l[p.len()..]; } out.push('\n'); }
    if out.ends_with('\n') && !s.ends_with('\n') { out.pop(); }
    out
}
fn main() {
    std::panic::set_hook(Box::new(|_| {}));
    let n: usize = std::env::args().nth(1).map_or(200_000, |x| x.parse().unwrap());
    let mut r = R(std::env::args().nth(2).map_or(20261227, |x| x.parse().unwrap()));
    let mut f = Found(BTreeMap::new());
    let rich = ["a", "b", "foo", " ", " ", " ", "-", "\n", "é", "你", "🔥", "/", ".", "1", "\u{301}", "\u{a0}", "\u{1b}[31m", "\u{1b}[0m"];
    let plain = ["a", "bb", "ccc", "dddd", " ", " "];
    let alg = |i: usize| if i == 0 { WrapAlgorithm::FirstFit } else { WrapAlgorithm::new_optimal_fit() };
    for _ in 0..n {
        let text = r.text(&rich, 9);
        let w = r.n(9);
        let ii = r.of(&["", "", "* ", "...."]); let si = r.of(&["", "", "  ", ">"]);
        let (bw, pts, al, sp, sep, crlf) = (r.n(3) > 0, r.n(3) == 0, r.n(2), r.n(2), r.n(2), r.n(4) == 0);
        let desc = format!("{text:?} width {w} indents {ii:?} {si:?} break_words {bw} preserve_trailing_space {pts} alg {al} splitter {sp} sep {sep} crlf {crlf}");
        let mk = || Options::new(w).initial_indent(ii).subsequent_indent(si).break_words(bw).preserve_trailing_space(pts)
            .wrap_algorithm(alg(al)).word_splitter(if sp == 0 { WordSplitter::HyphenSplitter } else { WordSplitter::NoHyphenation })
            .word_separator(if sep == 0 { WordSeparator::AsciiSpace } else { WordSeparator::new() })
            .line_ending(if crlf { LineEnding::CRLF } else { LineEnding::LF });
        let sz = text.len() * 4 + (ii.len() + si.len()) + w + usize::from(!bw) + al + sep + sp + usize::from(pts);
        let text2 = if crlf { text.replace('\n', "\r\n") } else { text.clone() };
        match catch_unwind(|| (wrap(&text2, mk()).iter().map(|l| l.to_string()).collect::<Vec<_>>(), fill(&text2, mk()))) {
            Err(_) => f.add("wrap or fill panics", sz, desc),
            Ok((lines, filled)) => {
                let le = if crlf { "\r\n" } else { "\n" };
                if filled != lines.join(le) { f.add("fill differs from wrap joined", sz, format!("{desc}: fill {filled:?} wrap {lines:?}")); }
                let min = display_width(ii).max(display_width(si)) + 2;
                if bw && !pts && w >= min { if let Some(l) = lines.iter().find(|l| display_width(l) > w) { f.add("a line is wider than width, with break_words", sz, format!("{desc}: {l:?} is {} wide", display_width(l))); } }
                let bare = |s: &str| s.chars().filter(|c| *c != ' ' && *c != '\n' && *c != '\r').collect::<String>();
                let kept: String = lines.iter().enumerate().map(|(i, l)| bare(l.strip_prefix(if i == 0 { ii } else { si }).unwrap_or("<no indent>"))).collect();
                if kept != bare(&text) && !(text2.split(le).next() == Some("") && !bw) { f.add("characters lost or added", sz, format!("{desc}: {lines:?}")); }
                if !pts { if let Some(l) = lines.iter().enumerate().find(|(i, l)| l.ends_with(' ') && l.as_str() != (if *i == 0 { ii } else { si })) { f.add("a line ends with a space", sz, format!("{desc}: {l:?}")); } }
                if pts { let all: String = lines.iter().enumerate().map(|(i, l)| l.strip_prefix(if i == 0 { ii } else { si }).unwrap_or("")).collect(); if all != text.replace('\n', "") { f.add("preserve_trailing_space loses spaces", sz, format!("{desc}: {lines:?}")); } }
            }
        }
        // fill_inplace behaves as fill() with the options of its documentation, but for trailing spaces
        let mut t = text.clone(); let tw = r.n(9);
        if catch_unwind(std::panic::AssertUnwindSafe(|| fill_inplace(&mut t, tw))).is_err() { f.add("fill_inplace panics", text.len(), format!("{text:?} width {tw}")); } else {
            let o = Options::new(tw).break_words(false).line_ending(LineEnding::LF).word_separator(WordSeparator::AsciiSpace).wrap_algorithm(WrapAlgorithm::FirstFit).word_splitter(WordSplitter::NoHyphenation);
            let want = fill(&text, o); let got: Vec<&str> = t.split('\n').map(|l| l.trim_end_matches(' ')).collect();
            if got.join("\n") != want { f.add("fill_inplace differs from fill", text.len() * 4 + tw, format!("{text:?} width {tw}: inplace {t:?} fill {want:?}")); }
        }
        // dedent and indent
        let d = r.text(&["a", " ", " ", "\t", "\n", "\n", "b c"], 9);
        let (got, want) = (dedent(&d), model_dedent(&d));
        if got != want { f.add("dedent differs from its model", d.len(), format!("{d:?}: got {got:?} expected {want:?}")); }
        let p = r.of(&["  ", "\t", "# "]); let id = indent(&d, p);
        if p.trim().is_empty() && dedent(&id) != dedent(&d) { f.add("dedent(indent(x)) differs from dedent(x)", d.len(), format!("{d:?} prefix {p:?}: {:?} and {:?}", dedent(&id), dedent(&d))); }
        // columns: each line has the total width
        let ct = r.text(&plain, 14); let (cols, total) = (1 + r.n(5), 5 + r.n(26)); let (lg, mg, rg) = (r.of(&["", "| "]), r.of(&["", " | ", " "]), r.of(&["", " |"]));
        if display_width(lg) + display_width(rg) + display_width(mg) * (cols - 1) + cols <= total {
            for l in wrap_columns(&ct, cols, total, lg, mg, rg) { if display_width(&l) != total { f.add("a line of wrap_columns is not total width", ct.len() + cols * 3 + total + lg.len() + mg.len() + rg.len(), format!("{ct:?} {cols} columns, total {total}, gaps {lg:?} {mg:?} {rg:?}: {l:?} is {} wide", display_width(&l))); break; } }
        }
        // unfill and refill on one simple paragraph
        let words: Vec<String> = (0..1 + r.n(6)).map(|_| r.of(&["a", "bb", "ccc", "dddd"]).to_string()).collect(); let para = words.join(" ");
        let (a, b) = (1 + r.n(14), 1 + r.n(14)); let (i1, i2) = (r.of(&["", "- ", "> ", "// "]), r.of(&["", "  ", "> ", "// "]));
        let o = |w| Options::new(w).initial_indent(i1).subsequent_indent(i2).break_words(false).wrap_algorithm(WrapAlgorithm::FirstFit);
        let filled = fill(&para, o(a)); let (un, uo) = unfill(&filled);
        let many = filled.contains('\n'); 
        if un.trim_start() != para { f.add("unfill does not give the text back", para.len(), format!("{filled:?}: {un:?}")); }
        if uo.initial_indent.trim_end() != i1.trim_end() || (many && uo.subsequent_indent != i2) { f.add("unfill finds other indents", para.len(), format!("{filled:?}: {:?} {:?}", uo.initial_indent, uo.subsequent_indent)); }
        if many && !filled.lines().any(|l| l.trim().is_empty() || ["-", ">", "//"].contains(&l.trim())) { let re = refill(&filled, Options::new(b).break_words(false).wrap_algorithm(WrapAlgorithm::FirstFit)); let di = fill(&para, o(b)); if re != di { f.add("refill differs from a direct fill", para.len(), format!("{filled:?} to {b}: {re:?} direct {di:?}")); } }
        // refill keeps the final line ending
        let e = format!("{filled}\n"); let re = refill(&e, b); if !re.ends_with('\n') { f.add("refill drops the final newline", e.len(), format!("{e:?}: {re:?}")); }
    }
    for (k, (c, m, _)) in &f.0 { println!("* {k}: {c} of {n}\n    {m}"); }
    println!("{} kinds", f.0.len());
}
