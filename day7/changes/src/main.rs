use std::env;
use std::fs;
use std::io;
use std::process;

#[derive(Debug, PartialEq)]
enum Change {
    Insert(String),
    Update(String),
    Delete(String),
    Other,
}

struct Counts {
    insert: usize,
    update: usize,
    delete: usize,
    other: usize,
}

fn extract_table(line: &str) -> String {
    match line.split_whitespace().nth(1) {
        Some(word) => word.trim_end_matches(':').to_string(),
        None => String::from("unknown"),
    }
}

fn parse_line(line: &str) -> Change {
    if line.contains("INSERT:") {
        Change::Insert(extract_table(line))
    } else if line.contains("UPDATE:") {
        Change::Update(extract_table(line))
    } else if line.contains("DELETE:") {
        Change::Delete(extract_table(line))
    } else {
        Change::Other
    }
}


fn count_file(path: &str) -> Result<Counts, io::Error> {
    let text = fs::read_to_string(path)?; // If file is missing, return Err immediately

    let mut counts = Counts {
        insert: 0,
        update: 0,
        delete: 0,
        other: 0,
    };

    for line in text.lines() {
        match parse_line(line) {
            Change::Insert(table) => {
                println!("INSERT -> {}", table);
                counts.insert += 1;
            }
            Change::Update(table) => {
                println!("UPDATE -> {}", table);
                counts.update += 1;
            }
            Change::Delete(table) => {
                println!("DELETE -> {}", table);
                counts.delete += 1;
            }
            Change::Other => counts.other += 1,
        }
    }

    Ok(counts) // Wrap the final counts inside the green Ok(...) box
}

fn main() {
    // Grab CLI arguments into a Vec (args[0] is the program name, args[1] is the file)
    let args: Vec<String> = env::args().collect();
    let path = if args.len() > 1 {
        &args[1]
    } else {
        "changes.txt"
    };

    match count_file(path) {
        Ok(counts) => {
            println!("---");
            println!("insert: {}", counts.insert);
            println!("update: {}", counts.update);
            println!("delete: {}", counts.delete);
            println!("other: {}", counts.other);
        }
        Err(err) => {
            eprintln!("Error reading '{}': {}", path, err);
            process::exit(1);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_insert() {
        let line = "table public.orders: INSERT: id[bigint]:200001";
        assert_eq!(parse_line(line), Change::Insert(String::from("public.orders")));
    }

    #[test]
    fn parses_update() {
        let line = "table public.orders: UPDATE: id[bigint]:200001";
        assert_eq!(parse_line(line), Change::Update(String::from("public.orders")));
    }

    #[test]
    fn parses_delete() {
        let line = "table public.orders: DELETE: id[bigint]:200001";
        assert_eq!(parse_line(line), Change::Delete(String::from("public.orders")));
    }

    #[test]
    fn parses_other() {
        assert_eq!(parse_line("BEGIN 742"), Change::Other);
        assert_eq!(parse_line("COMMIT 742"), Change::Other);
    }

    #[test]
    fn missing_file_returns_err_instead_of_panicking() {
        assert!(count_file("does_not_exist.txt").is_err());
    }
}