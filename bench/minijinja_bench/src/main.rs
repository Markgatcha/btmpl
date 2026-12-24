use minijinja::{path_loader, Environment, Value};
use std::fs;
use std::time::Instant;

fn bench_table(iters: usize) {
    let src = fs::read_to_string("bench/templates/table.html").expect("bench/templates/table.html (run from repo root)");
    let data: serde_json::Value = serde_json::from_str(&fs::read_to_string("bench/data/table.json").unwrap()).unwrap();
    let mut env = Environment::new();
    env.add_template("table.html", &src).unwrap();
    let tpl = env.get_template("table.html").unwrap();
    let ctx = Value::from_serialize(&data);
    for _ in 0..100 {
        let s = tpl.render(&ctx).unwrap();
        std::hint::black_box(s.len());
    }
    let mut total_bytes: usize = 0;
    let t0 = Instant::now();
    for _ in 0..iters {
        let s = tpl.render(&ctx).unwrap();
        total_bytes += s.len();
    }
    let ns = t0.elapsed().as_nanos() as u64;
    let per = ns / iters as u64;
    let per_bytes = total_bytes / iters;
    let mbps = (total_bytes as f64 / 1e6) / (ns as f64 / 1e9);
    println!("minijinja table iters={iters} total_ms={} ns_per_render={per} bytes_per_render={per_bytes} mb_per_s={mbps:.1}", ns / 1_000_000);
}

fn bench_site(iters: usize) {
    let data: serde_json::Value = serde_json::from_str(&fs::read_to_string("bench/data/site.json").unwrap()).unwrap();
    let pages = data["pages"].as_array().unwrap().clone();
    let site = data["site"].clone();
    let mut env = Environment::new();
    env.set_loader(path_loader("bench/templates/site"));
    let names: Vec<String> = pages.iter().map(|p| p["template"].as_str().unwrap().to_string()).collect();
    for n in &names {
        env.get_template(n).unwrap();
    }
    let n = names.len();
    for _ in 0..20 {
        for (name, page) in names.iter().zip(pages.iter()) {
            let tpl = env.get_template(name).unwrap();
            let ctx = Value::from_serialize(serde_json::json!({"site": site, "page": page}));
            let s = tpl.render(&ctx).unwrap();
            std::hint::black_box(s.len());
        }
    }
    let mut total_bytes: usize = 0;
    let t0 = Instant::now();
    for _ in 0..iters {
        for (name, page) in names.iter().zip(pages.iter()) {
            let tpl = env.get_template(name).unwrap();
            let ctx = Value::from_serialize(serde_json::json!({"site": site, "page": page}));
            let s = tpl.render(&ctx).unwrap();
            total_bytes += s.len();
        }
    }
    let ns = t0.elapsed().as_nanos() as u64;
    let per = ns / iters as u64;
    let per_page = ns / (iters as u64 * n as u64);
    let per_bytes = total_bytes / iters;
    let mbps = (total_bytes as f64 / 1e6) / (ns as f64 / 1e9);
    println!("minijinja site iters={iters} pages={n} total_ms={} ns_per_render={per} ns_per_page={per_page} bytes_per_render={per_bytes} mb_per_s={mbps:.1}", ns / 1_000_000);
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let table_iters: usize = args.get(1).and_then(|s| s.parse().ok()).unwrap_or(10000);
    let site_iters: usize = args.get(2).and_then(|s| s.parse().ok()).unwrap_or(2000);
    bench_table(table_iters);
    bench_site(site_iters);
}
