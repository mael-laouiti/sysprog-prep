# Rust Essentials – ITS8020 System Programming

Sources: course materials weeks 1–7 (Tavo Annus, ITS8020), github.com/kilpkonn/its8020-materials.

## Week 1 – Rust Basics

- History: 2006 Graydon Hoare side project; 2009 Mozilla sponsorship; **2015 Rust 1.0**; 2020 Mozilla drops it; 2021 **Rust Foundation**. Pre-1.0 compiler was OCaml, language was garbage collected; removed since: `obj` OOP keyword, typestate, pure functions.
- Variables:
  - `let a = 1;` – immutable, type inferred
  - `let b: f64 = 1.0;` – explicit type
  - `let mut c = true;` – mutable
  - `let c = "some str";` – **shadowing** (new variable, can even change type)
- Primitive types: `i8..i128`, `u8..u128`, `f32`, `f64`; `isize`/`usize` (arch-dependent); `bool`, `char` (unicode scalar).
- Tuples: `(1, "foo", true)`, access `.0 .1 .2`, destructuring `let (a, b, c) = t;`.
- Arrays: `[1,2,3,4,5]`, type `[i32; 5]`, `[3; 5]` = five 3s. **Out-of-bounds indexing panics** (vs C UB).
- Structs: `struct Foo { a: bool, b: u64 }`. Enums = **sum types**:  
`enum Foo { A, B(u8), C { x: bool, y: f32 } }` (C has no equivalent; union + tag is the poor-man's version).
- Functions: `fn foo(x: bool) { todo!() }`, last expression = return value (`Some(x)` without `return`).
- Control flow: `if/else if/else` (no parens; conditions must be `bool`), ternary via `let v = if y { a } else { b };`, `while cond {}`, `loop {}` (can `break value`), `for v in [1,2,3] {}`.
- **Pattern matching**: `match v { Some(it) => ..., None => ..., }` – must be exhaustive, no accidental fallthrough (vs C switch).
- Iterators (lazy, composable):
  ```rust
  numbers.iter().filter(|i| i > 0).map(|i| i * i).sum()
  ```
- **Traits** = interfaces: `trait Area { fn area(&self) -> f32; }` + `impl Area for Circle { ... }`.  
Generic bounds, three equivalent spellings: `fn f<T: Area>(v: T)`, `fn f<T>(v: T) where T: Area`, `fn f(v: impl Area)`.

## Week 2 – Tooling, Compilation, Running Programs

- Toolchain: **rustc** (compiler, gives object files; you rarely call it directly), system **linker** (usually static linking unlike C's dynamic default), **cargo** (package manager + build tool; packages = **crates**, also the smallest compilation unit; registry crates.io), **rustfmt** (formatter, inspired by gofmt's philosophy), **clippy** (opinionated linter).
- rustc codegen backends: **LLVM (default/stable)**, GCC (more archs), Cranelift (fast compiles).
- Compilation model = same as C: lexe/parse → AST → optimize on IR → object files → link.
- **Monomorphization**: generics resolved at compile time: code generated for each concrete type, with **mangled names** to avoid symbol conflicts (`_RNvCskwGfYPst2Cb_3foo16example_function`); = static dispatch: fast, bigger binaries, slower compile.
- **Dynamic dispatch**: `&dyn Trait` → fat pointer (ptr + vtable), like C++ virtual calls; `Vec<&dyn Animal>`.
- Static vs dynamic dispatch tradeoffs: static = faster runtime, larger binary, longer compile; dynamic = smaller, indirection cost; library author chooses via API surface.
- Pointers vs references: a **pointer** has no guarantees; a **reference** = pointer + invariants (never NULL, points to valid data, borrow-checked).
- **Fat pointers = pointer + metadata**: `&dyn Foo` carries vtable ptr, `&[bool]` carries slice length.
- No pointer arithmetic in Rust (possible via casts or `unsafe`, but avoid).
- Running programs: `std::process::Command`; one arg per `.arg("...")`.  
`Command::new("ls -la")` or `"ls | head"` **fails**: no implicit shell; `"*.rs"` is not globbed either.
- Shell basics: Multics coined the term (\~1964); Thompson shell (1971); Bourne shell `sh` (1979); POSIX standardizes shell behavior.

## Week 3 – Ownership, Borrowing, Lifetimes (most important topic)

- Rust manages memory without GC via **ownership**, checked at compile time.
- **Ownership rules**:
  1. Every value has an **owner**
  2. Only one owner at a time
  3. When the owner goes out of scope, the value is **dropped**
- RAII pattern (C++ term): scope exit frees resources (stack literal `"foo"` vs heap `String::from("foo")` both dropped at scope end; `String::new()`/`Vec::new()` do NOT allocate until pushed to).
- `Drop` trait: `fn drop(&mut self)`, called on scope exit or can be invoked via `drop(value)`; destructors.
- **Move semantics**: `let s2 = s1;` transfers ownership; **s1 is no longer usable** (a compile error if tried) = affine type system; prevents double-free/dangling automatically.
- **Copy types**: primitive types etc. defined `Copy`; `let s2 = s1;` copies and both remain valid; heap types without `Copy` move.
- **References &amp; borrowing**:
  - `&x` shared/immutable reference; many allowed at once
  - `&mut x` exclusive reference; only one, and no other references may coexist ("exclusive reference"); borrowed refs stay valid while the owner is valid.
- **Lifetimes**: every reference has one; usually elided/inferred (`fn identity(x: &str) -> &str` desugars to `fn identity<'a>(x: &'a str) -> &'a str`); explicit `'a` needed when the compiler can't infer relationships (e.g., two inputs, one output).
- `'static`: valid for the whole program (string literals, globals).
- **Variance** (`F<T>` vs subtyping of `T`):
  - `F<T>` **covariant**: subtyping passes through (`&'a T` is covariant in `'a`; longer lifetime is a subtype)
  - **contravariant**: subtyping reverses (function parameter positions)
  - **invariant**: no derived relation (`&mut T` is invariant)  
  Example: `let t: &'a str = s;` works because `'static` outlives `'a`.

## Week 4 – FFI, unsafe, std/core

- **ABI** = data layout in memory + how functions are called.
- A stable ABI enables: dynamic linking, incremental compilation across versions, hot reloading; downside: locks it in, prevents improvements.
- **Rust has no stable ABI**; solution: reuse the **C ABI** via `extern "C"`.
- Data types: `#[repr(C)] struct` to get C-compatible layout; `#[repr(packed)]` (no padding) and `repr(align(n))` are modifiers on top of `repr(C)`.
- Functions: `extern "C" fn foo(...)` or `extern fn` (implicitly C); call from C requires **`#[unsafe(no_mangle)]`** to disable name mangling.
- Declaring external C functions: `extern "C" { fn foo(arg: bool) -> u32; }`; link specific lib via `build.rs` with `println!("cargo:rustc-link-lib=...")` and `cargo:rustc-link-search=...`.
- Binding tools: **rust-bindgen** (C headers → Rust), **cbindgen** (Rust → C headers), `cc-rs` (compile C in build scripts), PyO3 (Python), mlua (Lua).
- **unsafe superpowers** (things safe Rust cannot do):
  1. Dereference raw pointers
  2. Call unsafe functions/methods (incl. FFI)
  3. Access/modify `static mut` variables
  4. Implement unsafe traits
  5. Access union fields
- Best practice: keep `unsafe` blocks small and **wrap FFI in safe Rust functions** that uphold the invariants for all callers (including multi-threaded ones).
- **Miri**: interpreter that detects UB in unsafe code; dynamic, not exhaustive, needs test execution.
- **libc**: Rust is built on top of `libc`-style syscalls; official `libc` crate.
- **std is layered**: `core` (no allocation, always available) ⊂ `alloc` (heap, needs allocator) ⊂ `std`; `#[no_std]` environments (bare metal) can use `core` and `alloc`.

## Week 5 – Parallelism, Concurrency, async

- Subprocesses: `Command::new("echo").arg("Hello").output().expect("...")`.
- Threads: `thread::spawn(move || { ... })` – needs `move` to take ownership of captured data (must be `'static` + `Send`).
- **Scoped threads**: `thread::scope` allows borrowing non-`'static` local data; joins automatically at scope end.
- Thread-local storage exists as another storage category (stack/heap/TLS).
- **`Send`** = safe to transfer to another thread; **`Sync`** = `&T` is safe to share to another thread (`T: Sync ⟺ &T: Send`); `unsafe impl Send/Sync` possible but correctness is on you.
- **Mutex** / **RwLock**: `m.lock().unwrap()` gives a guard; RwLock: multiple readers, single writer, but risk of writer starvation; `T` must be `Sync` for `RwLock<T>` to be `Sync`.
- **Atomics**: similar to C++; `std::sync::atomic` with `Ordering` (Relaxed/Release/Acquire/AcqRel/SeqCst).
- **Channels**: `std::sync::mpsc::channel::<T>()` gives sender/receiver; design issues to know: unbounded queue growth, dropped messages on panics, deadlocks possible.
- **async/await**:
  - async fn compiles to a state machine (**generator**) that implements `Future`
  - `enum Poll<T> { Ready(T), Pending }`
  - `trait Future { type Output; fn poll(&mut self) -> Poll<Output> }` (simplified; real signature also takes a `Context` with a `Waker` and uses `Pin<&mut self>`)
  - `poll_*` methods take `&mut self` because they must resume from where they left off internally
  - `.await` polls the future, propagating `Pending` upward; **never poll a future again after `Ready`** (may panic)
  - **Pin/Unpin**: async state machines can be **self-referential** (references to own locals); moving them would invalidate those references; `Pin` guarantees the value stays at its address; `Unpin` marks types that don't care (most normal types).
  - **Waker**: passed to `poll`; calling `wake()` tells the executor to poll again later (otherwise busy-polling would mean 100% CPU).
  - async functions are **lazy**: a future does nothing until polled/awaited; dropping a future cancels it.
  - Structured concurrency: futures and tasks nest cleanly (see async book).

## Week 6 – Windowing Systems (Xorg, Wayland)

- Windowing systems handle input/output and compositing, not just drawing.
- **X11**: client-server model; clients are apps (whether local or remote, e.g. over network), server = X server, talks to kernel/hardware; IPC commonly over Unix sockets; X can display remote apps (design from the 80s).
  - Confusing terminology: client app may run on a "server" while the X server runs on your laptop.
- **Wayland**: protocol + C library for display server &lt;-&gt; client communication; throws away the X server, **the compositor is the server**; apps render themselves (direct rendering) and hand buffers to the compositor; no remote display, security is stronger.
- Wire format published (references available in the course slides).
- GPU driver mess: two competing protocols – **GBM** (Mesa, Intel/AMD) vs **EGL** (Nvidia).
- Related topics: clipboard (X11 had shared PRIMARY selection; Wayland adds security, no global snooping), screenshot permission, wlroots layer-shell protocol.

## Week 7 – Design and Architecture

- Best approach to software development: **iterative improvement** – fix the most costly things first.
- **System boundary** = publicly exposed interface third parties build on (other teams/developers count as third parties); breaking changes there are the most expensive.
  - System boundaries are usually **versioned artifacts** (because we expect to break things eventually).
  - They can be **found** (users discover an interface organically) or **created** and advertised.
  - Main reason to create them: **the only real code reuse**; but boundaries are not free (must be maintained, changes are costly).
- Dependencies are part of a system's interface and usually part of the boundary too (fewer dependencies = more decoupled).
- Rules are different at the boundary: don't blindly apply DRY (specifying things twice can be intentional decoupling); simplicity over flexibility/power is often the wrong temptation at boundaries.
- **Powerful ⟺ less useful**: adding power to an abstraction always narrows its audience (make it less useful without making it more powerful = bad design).
- **Functions vs data as interfaces**: exposing only functions lets you freely change the data; exposing only data lets you freely change behavior; usually prefer the simpler/more stable one for the job.
- **Only test at boundaries**: don't test implementation details, test observable behavior; if the tests break while the API didn't change, the tests are testing the wrong thing.
- Documenting functions: inputs, outputs, side effects (panics, state mutation); prefer **types to text**.
- Docs kinds: reference, example, guide (how-to).
- OOP hot takes: forces categorization as a proxy for progress; useful low-hanging fruit, not a universal requirement.
- Final take: every unsolved work problem is a people problem; "every technical argument at its core is: 'I like this, you like that'".

## Cross-cutting comparison to remember (C ↔ Rust)


| concept             | C                                | Rust                                        |
| ------------------- | -------------------------------- | ------------------------------------------- |
| enums               | int constants                    | true sum types with payloads                |
| tagged struct+union | manual                           | `enum` with match                           |
| generic dispatch    | macros/`_Generic`/vtables        | monomorphization or `&dyn Trait`            |
| memory ownership    | conventions + docs               | ownership/borrowing system                  |
| strings             | `\0`-terminated arrays           | `String` (ptr+len+cap) / `&str` fat pointer |
| array bounds        | UB                               | panic                                       |
| OOM                 | malloc returns NULL              | abort (unless `try_reserve`)                |
| thread safety       | discipline (`-fsanitize=thread`) | `Send`/`Sync` at compile time               |
| slicing             | `ptr + count` pair               | `&[T]` fat pointer                          |
| destructors         | goto cleanup / attribute cleanup | `Drop` trait                                |