#![forbid(unsafe_code)]

use eloquence_rs::analyze_prose_json;
use std::env;
use std::io::{self, BufReader, BufWriter, Read, Write};

fn read_exact_or_eof<R: Read>(reader: &mut R, buf: &mut [u8]) -> io::Result<bool> {
    let mut read = 0usize;
    while read < buf.len() {
        match reader.read(&mut buf[read..]) {
            Ok(0) => {
                if read == 0 {
                    return Ok(false);
                }
                return Err(io::Error::new(
                    io::ErrorKind::UnexpectedEof,
                    "truncated frame header",
                ));
            }
            Ok(n) => read += n,
            Err(e) if e.kind() == io::ErrorKind::Interrupted => continue,
            Err(e) => return Err(e),
        }
    }
    Ok(true)
}

fn write_response<W: Write>(writer: &mut W, status: u8, data: &[u8]) -> io::Result<()> {
    writer.write_all(&[status])?;
    writer.write_all(&(data.len() as u32).to_le_bytes())?;
    writer.write_all(data)?;
    writer.flush()
}

fn run_worker() -> io::Result<()> {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut reader = BufReader::new(stdin.lock());
    let mut writer = BufWriter::new(stdout.lock());

    let mut header = [0u8; 5];
    while read_exact_or_eof(&mut reader, &mut header)? {
        let op = header[0];
        let len = u32::from_le_bytes([header[1], header[2], header[3], header[4]]) as usize;
        let mut payload = vec![0u8; len];
        if len > 0 && !read_exact_or_eof(&mut reader, &mut payload)? {
            break;
        }
        if op == 1 {
            let text = std::str::from_utf8(&payload).unwrap_or("");
            let json = analyze_prose_json(text);
            write_response(&mut writer, 0, json.as_bytes())?;
        } else {
            write_response(&mut writer, 1, b"unknown_op")?;
        }
    }
    Ok(())
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.iter().any(|a| a == "--worker") {
        if let Err(err) = run_worker() {
            eprintln!("eloquence-rs worker error: {err}");
            std::process::exit(1);
        }
        return;
    }
    if args.iter().any(|a| a == "--version") {
        println!("eloquence-rs {}", env!("CARGO_PKG_VERSION"));
        return;
    }
    println!("eloquence-rs: pass --worker for binary-framed stdio IPC");
}
