//! textwrap 0.16.4: four differences between the code and its documentation, each with a pull request waiting.
//!
//!     cargo run --example known
use textwrap::{core::display_width, dedent, fill, wrap, wrap_columns, Options};

fn main() {
    let keep = || Options::new(80).preserve_trailing_space(true);
    println!("652: fill {:?}, wrap {:?}", fill("foo  ", keep()), wrap("foo  ", keep()));
    println!("654: dedent {:?}", dedent("    foo\n\t\n    bar\n"));
    println!("658: dedent {:?}", dedent("  foo\r\n  bar\r\n"));
    let line = &wrap_columns("one two", 4, 10, "", "", "")[0];
    println!("659: total width 10, line {} wide", display_width(line));
}
