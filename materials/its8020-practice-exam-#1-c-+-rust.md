# Practice Exam #1 – C + Rust

Try it on paper first. Answers are at the bottom, don't peek.

## Part A – Write from memory (paper)

1. C: a `main` that opens `data.txt` for reading and prints an error to stderr if it fails. Use `FILE*` and `fopen`.
2. C: declare a struct `Point { int x, y; }`, allocate one with malloc, set fields via a pointer, free it.
3. C: a macro `ABS(x)` that is safe against precedence bugs.
4. C: spawn `ls -l` in a child process with `fork` + `execlp`, and have the parent wait for it.
5. Rust: a function `fn count_positive(v: &[i32]) -> usize` using an iterator chain.
6. Rust: a `struct Rect { w: f64, h: f64 }` with a `trait Area` implemented for it.
7. Rust: a `Vec<&dyn Animal>` holding two different types that share a trait.
8. C: the switch-on-tag dispatch for a `Shape` union (type code variant of polymorphism).

## Part B – MCQ (what happens behind the scenes)

**B1.** `int a[4] = {1,2,3,4}; int *p = a; printf("%d", *(p + 2));`
- A) prints 2
- B) prints 3
- C) prints the address of a[2]
- D) undefined

**B2.** `sizeof("hello")` where `char s[] = "hello"; char *p = s;` — what do `sizeof(s)`, `sizeof(p)`, `strlen(s)` return (on LP64)?
- A) 5, 8, 5
- B) 6, 8, 5
- C) 6, 6, 5
- D) 8, 8, 5

**B3.** `struct S { char a; int b; char c; };` on a typical 64-bit ABI, `sizeof(struct S)` is:
- A) 6
- B) 8
- C) 12
- D) 16

**B4.** `char dst[4]; strncpy(dst, "hello", 4); printf("%s", dst);` most likely:
- A) prints "hell"
- B) prints "hello"
- C) prints "hell" + garbage / reads out of bounds, because no NUL was written
- D) compiler error

**B5.** In C, `if (x = 0) { ... }`:
- A) compares x with 0 and does not enter the block
- B) assigns 0 to x; the assignment value is 0 so the block never runs, but it's almost certainly a bug
- C) assigns 0 to x; the block always runs
- D) compile error

**B6.** `int main() { fork(); fork(); fork(); printf("x\n"); }` — how many "x" lines?
- A) 3
- B) 4
- C) 8
- D) depends on the OS

**B7.** `let s1 = String::from("hi"); let s2 = s1; println!("{s1}");`
- A) prints "hi"
- B) compile error: value borrowed after move
- C) runtime panic
- D) prints garbage

**B8.** `let a = [1,2,3].map(|x| x).map(|x| x); a.map(|x| x).map(|x| x);` — how many `map` calls does the iterator actually execute?
- A) 6
- B) 3
- C) 0
- D) 2

**B9.** `let v: Vec<&dyn std::fmt::Debug> = vec![&1, &"two"];` — the size of each element on a 64-bit machine:
- A) 8 bytes
- B) 16 bytes (fat pointer)
- C) 24 bytes
- D) depends on the pointee

**B10.** `fn f(x: &i32) -> &i32 { x }` — the elided signature is:
- A) `fn f<'a>(x: &'a i32) -> &'a i32`
- B) `fn f(x: &i32) -> &'static i32`
- C) `fn f(x: &'static i32) -> &i32`
- D) it cannot compile

**B11.** Which printf call is corrupt?
- A) `printf("%s", "hi")`
- B) `printf(user_input)`
- C) `printf("%d", 5)`
- D) `puts("hi")`

**B12.** `Option<T>` in Rust is closest to which C pattern?
- A) NULL pointer convention
- B) tagged union (discriminated union)
- C) bool + separate variable
- D) errno

## Part C – Open questions

1. Why does C have no function overloading? What does this have to do with the ABI?
2. What is a calling convention? Name two things that can differ between ABIs.
3. Explain the difference between static and dynamic dispatch in Rust, and one tradeoff each.
4. What are Rust's three ownership rules, and what memory bugs does each one prevent?
5. Explain why `strtok` is neither thread-safe nor reentrant, and what its replacements are.
6. What is the difference between `&` shared and `&mut` exclusive references? What bug(s) does exclusivity prevent?
7. How does `poll` improve on `select`?
8. Explain GOT and why dynamically linked code can be loaded at any address (PIC/ASLR connection).
9. What is `volatile` for, and why is it NOT a thread-synchronization tool?
10. Rust has no stable ABI. How do you call Rust from C anyway?
11. Why can't you catch `SIGKILL`? Give one practical use of `setuid` files.
12. What is a fat pointer in Rust? Give two kinds.

## Part D – Spot the bugs

### D1 (C)
```c
void copy(char *dst, const char *src) {
    while (*src)
        *dst++ = *src++;
    *dst = '\0';
}

int main(void) {
    char buf[8];
    copy(buf, "Hello, beautiful world");
    puts(buf);
}
```
List at least 2 problems.

### D2 (C)
```c
char *make_greeting(const char *name) {
    char greeting[64];
    snprintf(greeting, sizeof greeting, "Hello, %s!", name);
    return greeting;
}
```

### D3 (C)
```c
#define SQUARE(x) x * x
int main(void) {
    printf("%d\n", SQUARE(1 + 2));
}
```
What prints? Why? Fix it.

### D4 (C)
```c
int fd = open("data.txt", O_WRONLY);
if (fork() == 0) {
    execlp("sort", "sort", "data.txt", NULL);
}
wait(NULL);
unlink("data.txt");
printf("done\n");
```
Which fd mistake is hidden here, and one more issue (hint: parent and child and the file)?

### D5 (C)
```c
int *p = malloc(10 * sizeof(int));
for (int i = 0; i <= 10; i++)
    p[i] = i;
```

### D6 (Rust)
```rust
fn main() {
    let v = vec![1, 2, 3];
    let r = &v[0];
    let mut v = v;   // shadowed
    v.push(4);
    println!("{r}");
}
```
Does this compile? Why / why not (think about the borrow checker, not runtime)?

### D7 (Rust)
```rust
fn owned(s: String) -> String { s }
fn main() {
    let s = String::from("hi");
    owned(s);
    let t = s;      // moving again after the call
    let u = owned(String::from("x"));
    println!("{u}");
}
```
Which line fails and why? Fix it in two different ways.

### D8 (Rust)
```rust
use std::rc::Rc;
use std::thread;

fn main() {
    let data = Rc::new(vec![1, 2, 3]);
    thread::spawn(move || {
        println!("{:?}", data);
    });
}
```
What happens and why? What trait is missing conceptually?

### D9 (Rust)
```rust
fn nth_char(s: &str, n: usize) -> char {
    let bytes = s.as_bytes();
    bytes[n] as char
}
fn main() {
    let s = String::from("héllo");
    println!("{}", nth_char(&s, 1));
}
```
Two problems: one safety bug that safe Rust is supposed to catch, one about what the code actually returns.

### D10 (mixed / concept)
Given the same logical bug (a shared mutable value read while being modified), describe how C lets it happen silently at runtime, and how Rust stops it at compile time. Name the C tool you would use to catch it at runtime, and the two Rust traits involved.

---
---

# Answer key

## Part A (model answers)

**1.**
```c
#include <stdio.h>
int main(void) {
    FILE *f = fopen("data.txt", "r");
    if (!f) {
        fprintf(stderr, "couldn't open data.txt\n");
        return 1;
    }
    fclose(f);
    return 0;
}
```

**2.**
```c
typedef struct { int x, y; } Point;
Point *p = malloc(sizeof *p);   // check p != NULL!
p->x = 1; p->y = 2;
free(p);
```

**3.** `#define ABS(x) ((x) < 0 ? -(x) : (x))`

**4.**
```c
#include <unistd.h>
#include <sys/wait.h>
int main(void) {
    if (fork() == 0) {
        execlp("ls", "ls", "-l", (char *)NULL);
        _exit(1);            // exec only returns on failure
    }
    wait(NULL);
    return 0;
}
```

**5.**
```rust
fn count_positive(v: &[i32]) -> usize {
    v.iter().filter(|x| **x > 0).count()
}
```

**6.**
```rust
struct Rect { w: f64, h: f64 }
trait Area { fn area(&self) -> f64; }
impl Area for Rect {
    fn area(&self) -> f64 { self.w * self.h }
}
```

**7.**
```rust
trait Animal { fn speak(&self) -> String; }
struct Cat; struct Dog;
impl Animal for Cat { fn speak(&self) -> String { "meow".into() } }
impl Animal for Dog { fn speak(&self) -> String { "woof".into() } }
fn main() {
    let animals: Vec<&dyn Animal> = vec![&Cat, &Dog];
    for a in animals { println!("{}", a.speak()); }
}
```
Note: `Vec<&dyn Animal>` elements are **fat pointers** (data ptr + vtable ptr).

**8.**
```c
enum { SHAPE_CIRCLE, SHAPE_RECT };
typedef struct {
    int type;
    union {
        struct { double r; } circle;
        struct { double w, h; } rect;
    };
} Shape;
double Shape_area(const Shape *s) {
    switch (s->type) {
        case SHAPE_CIRCLE: return 3.14159 * s->circle.r * s->circle.r;
        case SHAPE_RECT:   return s->rect.w * s->rect.h;
    }
    return 0;
}
```
The tag must be the first member so all variants stay layout-compatible (offsetof).

## Part B

- B1: **B** — `p + 2` advances 2 * sizeof(int) = 8 bytes from the base address.
- B2: **B** — array includes `\0` (6), pointer is 8 bytes on 64-bit, strlen is 5.
- B3: **C** — alignment for the int forces padding after both chars: `c, pad, pad, int, char` = 12. Reordering `int, char, char` would give 8.
- B4: **C** — `strncpy` stops at n bytes and leaves it **unterminated**; printf reads past the buffer.
- B5: **B** — the expression value of `x = 0` is 0, so the branch never runs and the condition you meant is never checked. One of the classic `=`/`==` bugs.
- B6: **C** — each fork doubles the process count: 2³ = 8 processes, each prints once.
- B7: **B** — `String` is not `Copy`; `let s2 = s1` moves it, using s1 is a compile error.
- B8: **C** — iterator adapters are lazy; nothing runs without a consumer (`.count()`, `for`, ...).
- B9: **B** — a `&dyn Debug` is two words: data pointer + vtable pointer.
- B10: **A** — one reference parameter: the output gets the same elided lifetime.
- B11: **B** — using user input as the format string allows `%s/%n` to read/write arbitrary memory (the iPhone WiFi SSID bug).
- B12: **B** — a Rust enum is a tagged union, so `Option<T>` encodes the None case in the type, unlike NULL-pointer conventions in C.

## Part C (key points)

1. Name mangling: overloading would require distinguishing symbol names per signature, but C has no ABI-level mangling scheme. The symbol table has one name per function, and the C ABI is the lowest common denominator that every other language already calls into.
2. A calling convention defines how args are passed (registers vs stack, order RTL for C), who cleans the stack (caller in the C convention), where the return address goes, and how return values are returned. Two differences: first args in registers vs pushed on the stack (newer archs prefer registers); the branch for who pops the arguments (caller vs callee).

3. Static dispatch (monomorphization): each concrete type gets its own compiled function with a mangled name. Fast at runtime, larger binary, slower compilation. Dynamic dispatch (`&dyn Trait`): each object carries a vtable pointer, the call is an indirect jump. Smaller code, small runtime indirection cost, could prevent inlining.

4. (1) every value has one owner → no ambiguity about who frees (prevents leaks and double-free); (2) single owner at a time → moving invalidates the old binding (prevents use-after-free / double-free); (3) owner out of scope → value dropped deterministically (prevents leaks, gives RAII-style cleanup).

5. `strtok` stores the resume position in a global (static) variable. Threads: global is shared, two threads corrupt each other's parse. Reentrancy: you can't nest two parses in one thread, and it also **modifies the input string** by writing `\0` over delimiters. Replacements: `strtok_r(str, delim, &save)` (POSIX) or `strsep` (BSD).

6. `&T`: many shared, read-only refs allowed simultaneously; `&mut T`: exclusive, no other refs may coexist. Exclusivity prevents data races and iterator invalidation (reading while mutating), which in C is silent memory corruption and in Rust is a compile error.

7. `select`'s fd_set has a fixed size (FD_SETSIZE, often 1024), must be rebuilt after every call since the sets are destroyed, and needs you to pass highest-fd+1. `poll` uses a caller-sized array of `struct pollfd`, you can cleanly split events vs revents, and the set survives across calls (only revents is written).

8. Shared libraries are compiled position-independent (no absolute addresses). Every global/function access goes through the GOT, a table filled by the dynamic loader at load time. Because all addressing is relative (to the instruction pointer), the loader can map a library anywhere in the address space, enabling ASLR and sharing the same pages between processes.

9. `volatile` tells the compiler not to cache, optimize away, or reorder accesses to a variable, because its value can change without the compiler seeing it: memory-mapped device registers, `sig_atomic_t` signal flags. It says nothing about atomicity vs other threads (no memory barriers, no indivisible read-modify-write). For threads you need C11 `_Atomic`/atomics or a mutex.

10. Opt in to the C ABI: `#[repr(C)]` for structs, `extern "C" fn` for functions, `#[unsafe(no_mangle)]` so the symbol name isn't mangled, then declare the functions with `extern "C" { ... }` on the C side / or run cbindgen to generate the header.

11. `SIGKILL`/`SIGSTOP` are handled entirely by the kernel, before the signal reaches userspace; otherwise a program could refuse to die, so there is no handler hook at all. `setuid` on an executable makes it run with the owner's (e.g. root's) privileges, e.g. `/bin/su`, `passwd`; needed for controlled privilege elevation.

12. A fat pointer = data pointer + metadata. `&dyn Trait` carries a vtable pointer; `&[T]`/`&str` carry the length. A normal `*const T`/reference is one word.

## Part D

**D1.** (1) No bound on the copy: `dst` is 8 bytes, src is 22 chars → stack buffer overflow, the classic CVE shape. The function should take a destination size and stop at it (`snprintf` / `strlcpy`-style). (2) Implicit contract issue: no way to detect truncation, so the caller can't know the string was cut. Also nothing in the signature documents buffer size → API design bug.

**D2.** `greeting` is a stack array; the function returns a dangling pointer to it. `puts` reads freed stack memory = undefined behavior. Fix: allocate with malloc+snprintf and return, or take a `(dst, size)` pair, like `snprintf`.

**D3.** Prints **5**, not 9. `SQUARE(1 + 2)` expands to `1 + 2 * 1 + 2`. Fix: parenthesize every parameter and the whole macro: `#define SQUARE(x) ((x) * (x))`.

**D4.** (1) `open`'s return is never checked and `fd` is never closed: an fd leak in every run. (2) The child inherits the still-open `data.txt` descriptor; when you later want to redirect output or the file grows, this stale descriptor survives exec (file descriptors are not closed on exec unless `O_CLOEXEC`). (3) `execlp`'s return value is not checked: on failure it returns -1 and the child keeps running the parent's code, so the child then calls `wait()` for its own children (none) and **also runs `unlink` and prints `done`**, so you'd likely unlink the file early and see the message twice. (4) `unlink` immediately after `wait` is fine ordering-wise, but nothing guarantees the output ordering if the child is slow. Also: `data.txt` is being sorted but output goes to the terminal, not written back.

**D5.** Off-by-one: `i <= 10` writes `p[10]`, one past the end of the 10-element allocation. Heap overwrite, UB, often silent corruption. Also no `if (p == NULL)` check on malloc's return, and no `free(p)` after use.

**D6.** It does not compile. `let r = &v[0]` borrows `v`; `let mut v = v` and `v.push(4)` try to mutate `v` while `r` is still alive (used in the println). NLL: the borrow must live until its last use, so the move/mutation is rejected. Conceptually this is exactly the `&mut`-is-exclusive rule; the code compiles if `r` is dropped before moving/pushing, or if you print `r` first.

**D7.** The line `let t = s;` (and using s after) fails: `owned(s)` took ownership by value, so `s` was moved on the call and is dead afterward. Fixes: (1) pass a reference or clone: `owned(s.clone())` or `owned(&s)` with signature `fn owned(s: &str)`; (2) give ownership back: make the function return ownership again / use `std::mem::take`, e.g. `let s = owned(s);`.

**D8.** Compile error: `Rc` is not `Send`, so it can't cross into `thread::spawn`, which requires the closure's captures to be `Send`. `Rc`'s refcount updates are not atomic, so sharing across threads is a data race; `Rc`'s counterpart is `Arc` (atomic refcount), which is `Send + Sync`. Also worth mentioning: non-`'static` data isn't allowed either (use scoped threads for that).

**D9.** (1) `bytes[n]` indexes a slice, so a panic instead of UB, but it is still unchecked at the type level: `&str`/`[u8]` don't carry safe indexing semantics, and `usize` can exceed the length: safe Rust panics but only at runtime. This is exactly where C would just read out of bounds; write it with `bytes.get(n)` and return `Option<char>` to push the check to compile-time-verified API design. (2) `bytes[1]` will panic/abort for "héllo"? No: it compiles; the real bug is conceptual: `bytes[1] as char` takes one **byte** and casts it, so for a string containing a multi-byte UTF-8 character (`é` is 2 bytes), it returns a Latin-1 garbage char (byte value 0xC3 = 'Ã'), not intended. Correct: slice the string with `s.chars().nth(n)` or `&s[n..].chars().next()`. This is the classic "char vs byte" trap: `&str` is UTF-8, and `[u8]` indexing gives bytes, not chars.

**D10.** In C, an unsynchronized shared write is a data race and often silently corrupts memory due to interleaved read-modify-write instructions (non-atomic CPU operations), only caught at runtime by **ThreadSanitizer** (`-fsanitize=thread`), or prevented with atomics/pthreads mutex. In Rust, the same pattern is rejected at compile time: `&mut` exclusivity (no reader can coexist) plus the `Send`/`Sync` traits, which decide at compile time what may move to or be shared between threads.