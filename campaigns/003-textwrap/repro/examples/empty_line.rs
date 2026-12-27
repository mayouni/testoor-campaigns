//! textwrap 0.16.4: whether an empty line gets the second indent depends on the first indent and on break_words.
//!
//!     cargo run --example empty_line
use textwrap::{wrap, Options};

fn main() {
    for (first, break_words) in [("* ", true), ("* ", false), ("", true)] {
        let options = Options::new(9).initial_indent(first).subsequent_indent("> ").break_words(break_words);
        println!("first indent {first:?}, break_words {break_words}: {:?}", wrap("a\n\nb", options));
    }
}
