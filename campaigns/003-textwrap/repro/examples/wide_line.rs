//! textwrap 0.16.4: after a line break in the text, a line is measured with the first indent and printed with the
//! second. With a longer second indent it comes out wider than the width; with a shorter one it breaks too early.
//!
//!     cargo run --example wide_line
use textwrap::{core::display_width, wrap, Options, WrapAlgorithm::FirstFit};

fn show(title: &str, text: &str, options: Options) {
    println!("{title}, width {}", options.width);
    for line in wrap(text, options) {
        println!("  {:>2} wide  {line:?}", display_width(&line));
    }
}

fn main() {
    let twelve = || Options::new(12).wrap_algorithm(FirstFit);
    show("second indent of 4", "one two three\nfour five six seven", twelve().subsequent_indent("    "));
    show("first indent of 4", "one two\nfour five six seven", twelve().initial_indent("    "));
}
