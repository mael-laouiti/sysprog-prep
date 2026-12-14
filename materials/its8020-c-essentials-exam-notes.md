# C Essentials – ITS8020 System Programming

## 1. Language Introduction

- Created in the 1970s (K&R); still used for OS lower levels, system libraries, embedded, and as the base of Python/Ruby interpreters. Modern OS APIs are C-style (the C ABI is the lingua franca between languages).
- Characteristics: structured programming, static typing, units = variables + functions, preprocessor macros. **No** classes, inheritance, polymorphism, exceptions, closures, generics, overloading (ABI problem), async.
- Three main compilers: **GCC** (builds Linux, most free software), **LLVM/Clang** (Apple, GPU tooling; LLVM is the library, Clang the C/C++ frontend), **MSVC** (Windows, better for C++). All are actually C++ programs.
- Standards: C89 (ANSI) → C95 (wide chars) → C99 (stdint, VLAs, complex) → C11 (`_Generic`, threads, atomics) → C17 (fixes) → C23 (big changes: `nullptr`, `constexpr`, `#embed`, binary literals).
- System programming = programs used by other programs (vs application programs; kernel = OS programming). System programs must be small, fast to load, low resource use.
- Course targets Unix/POSIX systems: Linux (POSIX-like, not real Unix), macOS (certified UNIX), BSDs, some Windows.
- Compile: `cc hello.c` → `a.out`. Pipeline: **cpp (preprocess) → compiler (to asm) → assembler (→ .o) → linker (→ executable)**; `cc` drives all steps.
- File types: `.c` source, `.h` headers (declarations only), `.s/.S` asm, `.o` object, `.a` static lib, `.so` shared lib (Linux), `.dll` (Windows), `.dylib` (macOS).
- Control flow: `if/else`, `while`, `do while`, `for`, `switch/case/default`, `goto` (still used for error handling), `break`, `continue`, `return`. `for` is the workhorse: `for (item = list->head; item != NULL; item = item->next)`.
- `for` loops, increment: `++a` (increment before use) vs `a++` (use then increment). Identical in C for `for` loops; differs in C++.
- Operators: arithmetic `+ - * / %`; bitwise `~ & | ^ << >>`; logical `&& || !` (boolean level, short-circuit: `7 && 14 == 1` vs `7 & 14 == 6`); comparisons; ternary `cond ? a : b`; comma operator (evaluates series, returns last value); assignment ops return the assigned value (`a = b` inside `if` is legal, classic bug).
- Precedence (highest→lowest): postfix `() [] . ->` / unary `++ -- ! ~ * & cast` / `* / %` / `+ -` / `<< >>` / relational / `== !=` / `&` / `^` / `|` / `&&` / `||` / `?:` / assignment / `,`.
- Types: `int` default; modifiers `short`, `long`, `unsigned`, `signed` (combinable: `unsigned short int`; `int` droppable).
- Data models (64-bit): **LP64** = Linux/macOS/BSD (long = 64); **LLP64** = Windows (long = 32, long long = 64). C standard only guarantees minimums.
- `<stdint.h>`: `int8_t..int64_t`, `uint8_t..uint64_t` – use when size matters. `uintptr_t` holds a pointer as integer.
- `char` = byte; signedness implementation-defined (use `uint8_t` for byte arithmetic). Wide: `wchar_t`, `char16_t`, `char32_t`, C23 `char8_t`.
- `size_t`: unsigned size type; `sizeof` returns byte size (works on types and variables).
- Literals: decimal `42`, octal `052`, hex `0x2a`, binary `0b101010` (C23); suffixes `u`, `l`, `ll`, `ull`. No negative literals: `-42u` is 4294967254 when printed as `%u` (bits are the same, interpretation differs).
- Floats: `float` (32-bit IEEE-754), `double` (64-bit), `long double` (80-bit x87, rare), `_Float16` for ML.
- Strings: `char text[] = "Hello"` → 6 bytes with `\0` included in `sizeof`.
- printf basics: `%d %u %ld %lld %llu %zu %c %s %ls %f %.3f`.
- Functions: single return value, default type `int`, unique name; how args are passed = **calling convention** (part of the ABI). Not a functional language (no closures).
- Declaration before use: prototype `int add_three(int a, int b, int c);` vs definition. Multiple declarations OK if types match.
- `void`: `void foo()` = unspecified args (bad, fixed in C23); `void foo(void)` = no args.

## 2. Data and Memory

- **Stack**: stores args + locals; enables recursion and reentrancy; auto-freed on return; hardware supported; too-deep recursion = stack overflow.
- **Calling convention / ABI**: args in registers (modern) or pushed RTL on stack; caller cleans up (C convention); return address on stack (x86) or register (ARM/RISC-V); stack frame tracked by dedicated register; stack grows **downward** (universal).
- Multiple return values: return a struct, or fill via pointer args (`void get_values(int *a, int *b)`).
- Error handling: return value conventions + `errno`, `goto` cleanup, `setjmp/longjmp` (non-local goto).
- Arrays: sequential storage; `sizeof(arr)/sizeof(arr[0])` gives element count; **arrays decay to pointers** when passed (`int arr[3]` ≡ `int *`), so pass the size too: `int sum(size_t count, int array[])`; C99 VLA syntax `int array[count]`.
- Location: global arrays in data segment, locals on stack (big locals can overflow the stack).
- Multidimensional arrays: row-major order (Fortran is column-major).
- **Structs**: memory layout declarations, no code generated; `struct mystruct { int a; float b; uint64_t c; };` with semicolon. Initialization: positional `{1, 2.0, 3}` or designated `.a = 1` (rest zeroed).
- **Alignment/padding**: `struct {int a; uint64_t c; float b;}` = 24 bytes with padding vs 16 if ordered well. Layout differences are part of ABI. Arrays inside structs are stored inline.
- **Unions**: all members at offset 0 (memory overlap); classic tagged value: `struct manytype { int type; union value value; };` (Rust enums = discriminated unions). C11 anonymous struct/union members.
- **Bit fields**: `int a : 5;` – field width in bits after `:`; used for hardware/register layouts; much is implementation-defined (order, packing, signedness of plain `int`); C23 `_BitInt(N)`.
- **Pointers**: just numbers = memory addresses; `*` binds to the variable (`int *a, *b`); `&` takes address, `*` dereferences, `->` for struct pointers (`fp->a` ≡ `(*fp).a`).
- `NULL` = 0 (macro, usually `((void*)0)`); C23 adds `nullptr` keyword. Always check.
- Pointers ≈ arrays: pointer can be indexed `ptr[1]`; **pointer arithmetic** moves by `sizeof(type)` (`ptr+1` on `int*` = +4 bytes; `ptr[1] ≡ *(ptr+1) ≡ 1[ptr]`). For byte steps cast to `char*`.
- `void*`: pointer to unknown type, casts in/out implicitly.
- Dynamic memory (`<stdlib.h>`): `malloc(size)` (returns NULL on OOM, check it!), `free`, `calloc(num, size)` (zeroed), `realloc` (may move). Arrays: `malloc(sizeof(int) * 3000)`.
- Pointer to pointer: `int **c = &b;` needed for arrays of strings etc.
- **const correctness**: `const int *p` = pointed data read-only; `int * const p` = pointer itself const; rule: const applies to what precedes it ("east const"). Doubled indirection non-const→const needs explicit cast. Purpose = API contract "I won't modify this" + optimization.
- **C strings**: byte arrays terminated by `\0`; no length info, length is O(n); fast truncation (insert 0) but missing terminator = overflow/security bugs. Prefer tracking length separately.
  - `<string.h>`: `strlen`, `strcpy`, `strcat`, `strcmp` (unsafe-ish: no dest size checks; `strcmp`: 0 equal, sign for < >).
  - `n` versions: `strnlen`, `strncpy` (**not guaranteed to NUL-terminate!**), `strncat` (does terminate), `strncmp`, `strndup`.
  - BSD: `strlcpy/strlcat` (take full dest size, always NUL-terminate unless too small, return detects truncation; in glibc ≥ 2.38).
  - C11 Annex K `_s` versions: `strcpy_s` etc.; truncation is a runtime error.
- Memory management strategies: stack allocation / reference counting / garbage collection / GCC `__attribute__((cleanup(fn)))` automatic cleanup.
- Diagnostics: **Valgrind**, GDB/LLDB, **AddressSanitizer** (`-fsanitize=address`), MemorySanitizer (uninitialized), UBSan (`-fsanitize=undefined`), malloc wrappers, `LD_PRELOAD` stub libs.

## 3. Build Systems

- Code reuse -> functions; headers contain declarations only; compile together: `gcc -o program main.c func.c` (headers not compiled directly).
- **Linkage**: `static` = internal to the .c file (use it everywhere possible: no name clashes, enables inlining); `extern` imports globals.
- Include guards: `#ifndef A_H / #define A_H / #endif` or `#pragma once`.
- **CPP = separate language** run before compilation: `#include`, `#define/#undef`, `#if/#ifdef/#ifndef/#else/#elif/#endif`, `#error`, `#pragma`, `#line`, `#embed` (C23). `-E` shows output of preprocessing only; `-DDEBUG` defines on command line.
- **Macros** (parameterized): parameters are pasted as text → parenthesize everything: `#define MAX(a,b) ((a) < (b) ? (b) : (a))`. Multiline: escape newlines with `\`; multi-statement macros: wrap in `do { ... } while(0)`. `#` stringifies, `##` glues tokens.
- Constants: `#define` or `enum Status { NONE = 0, SUCCESS, FAIL };` (enum = int).
- `typedef`: `typedef unsigned char byte;` simplifies types, especially function pointers.
- Toolchain: cpp → `cc -E` (.i) → compiler (.s) → `as` (.o) → `ld` (executable/.so); `ar` makes `.a`.
- Include `<...>` = system, `"..."` = local dir; `-I` adds include paths; `-l` links library (`-lm` for math), `-L` adds library search path. Note: library flags go after objects (LDLIBS vs LDFLAGS).
- **Static vs dynamic libs**: static = copied into program (big, can't update); dynamic = loaded at runtime, shared between processes, loadable by name at runtime (dlopen), but fixed search paths hurt "portable" binaries on Linux.
- Build shared: `gcc -o libstuff.so -shared -fPIC stuff.c` (+ `-Wl,-soname,libstuff.so`); macOS: `.dylib`, `-install_name`; Windows: `.dll` + import library.
- Partial builds: compile each .c to `.o` with `-c`, relink; touch-checking via timestamps is what **Make** automates (dependency graph).
- **Makefile rules**: `target: deps` + TAB-indented commands; variables `CC ?= gcc`, `$(CFLAGS)`; wildcards: `%.o: %.c` with `$@` (target), `$<` (first dep), `$^` (all deps); built-in rules use `CFLAGS`, `LDFLAGS`, `LDLIBS`; phony targets `all clean install` listed in `.PHONY`; `make -j N` parallel, `-f file`, `-C dir`; auto-deps via `-MMD -MP`; GNU-specific `ifeq` conditionals.
- **pkg-config**: `pkg-config --cflags --libs sdl2` prints required flags.
- Autotools: legacy configure script generator (configure.ac + Makefile.am → autoreconf; then ./configure; make; make install).
- **CMake**: build-file generator (default Makefiles, also Ninja, VS, Xcode); out-of-source builds: `cmake -B build -S . && cmake --build build && cmake --install build`; `CMakeLists.txt`: `cmake_minimum_required`, `project(program C)`, `add_executable`, `target_compile_options`, `target_link_libraries`; cache in CMakeCache.txt; useful vars: `CMAKE_BUILD_TYPE` (Debug/Release/...), `CMAKE_PREFIX_PATH`, `BUILD_SHARED_LIBS`; tests: `enable_testing()` + `add_test` → `ctest`; find libraries: `find_package(CURL REQUIRED)`, `find_package(PkgConfig)` + `pkg_check_modules`.
- **Meson**: Python-based, uses Ninja; `meson.build`: `project('tutorial', 'c')` + `executable('demo', 'main.c')`; options `-Dopt=value`.

## 4. Terminal and Text

- Terminal history: Teletype 33 (ASCII, used to write Unix), DEC VT100 (ANSI escape codes). Unix is file-oriented: devices are files, IO redirectable; hence no files named CON/LPT1 in Windows.
- Vocabulary: console = app/system mode for text apps; terminal = now terminal emulator; CLI = text command program; **shell** = OS CLI + scripting (e.g. bash, PowerShell); **PTY** = pseudoterminal with master/slave sides (terminal emulator creates a PTY and runs the shell on the slave).
- **ASCII**: 7-bit; Unicode is 21-bit, UTF-8 identical for U+0000–U+007F; A–Z consecutive, cases differ by 32; caret notation: Ctrl+key flips bit 7 of the letter (^H = 0x08 backspace). IBM's 8-bit EBCDIC survives in mainframes.
- Key control chars: `00` NUL (`\0`), `03` ETX (^C interrupt), `04` EOT (^D EOF), `08` BS, `09` HT `\t`, `0A` LF `\n`, `0D` CR `\r`, `1A` SUB (^Z), `1B` ESC (`\x1b`, not standard `\e`), `7F` DEL (backspace).
- Line separators: Windows CRLF `\r\n`, Unix `\n` (C text mode inserts `\r` automatically; HTTP/SMTP require CRLF).
- **Standard streams**: `stdin`, `stdout`, `stderr` (`FILE *`; fds 0, 1, 2).
- IO functions: `puts` (adds newline) / `fputs` (no newline); `gets` (banned, no bounds) / `fgets` (max count); `getchar/putchar` return `int` to allow `EOF`; `fopen` modes `r w a b (+)`; `fclose`, `fflush`; `fread/fwrite` for binary blocks.
- printf family: `printf`, `fprintf(stream,...)`, `sprintf` (never), **`snprintf`** (bounded, returns needed length, NULL buf trick for sizing). Format: `%[flags][width][.precision][length]code`; flags `-` left, `0` zero-pad, `+`/space sign; `*` reads width from args; codes `d i u o x X c s f e g p %%`. Length mods: `%hhu %hu %u %lu %llu`; `<inttypes.h>` macros `PRIu64`. Dangerous: format string must never be user-controlled (`%n` writes memory). scanf family: `%d`, `%s` (width limit!), `%[set]`, `%[^...]`, returns number of assignments or EOF.
- Variadic functions (`<stdarg.h>`): `...` last param; `va_start(args, last)`, `va_arg(args, T)`, `va_copy`, `va_end`; no count is passed, the interface must convey it (like printf's format string). `vprintf/vfprintf` take a `va_list`, enabling wrappers (e.g. logger).
- ANSI escape codes: `ESC[...m`: `0` reset, `1` bold, `3` italic, `4` underline; colors `30–37` fg, `40–47` bg, bright `90–97`/`100–107`; cursor: `A/B/C/D` move, `n;m H` position, `2J` clear, `?25l/?25h` hide/show cursor, `?1049h/l` alt buffer. Windows: enable via `ENABLE_VIRTUAL_TERMINAL_PROCESSING` + `SetConsoleMode`.
- Terminal Size: `ioctl(STDOUT_FILENO, TIOCGWINSZ, &winsize)`; `isatty(3)` check.
- Raw input/non-canonical: `termios` `tcgetattr`; clear `ECHO | ICANON` in `c_lflag`; `tcsetattr`, restore on exit, `reset` command. Special keys send multi-char ESC sequences; Ctrl = control code, Alt-a = `^[a`.

## 5. Unix System

- Unix born multi-user (time-sharing) on PDP-11; design principles: everything is a file, plain text formats, single root `/` filesystem, small tools that compose, multiuser + permissions, program the system from within itself.
- Derivatives: BSD (Free/Open/NetBSD), AIX, HP-UX, macOS (XNU = Mach + BSD), Solaris. **POSIX** (1985) portability standard; **SUS** certification = right to call it UNIX (macOS has both).
- GNU project (1983, Stallman, FSF) + Linux kernel (1991, Torvalds) = distributions (GNU/Linux). Licensing: **GPL** (viral: derived code must stay open-source) vs **BSD** (keep notice only) vs public domain.
- FHS paths: `/bin` binaries, `/dev` devices, `/etc` config, `/home`, `/lib`, `/mnt`, `/proc` (process info as files), `/sys`, `/tmp`, `/usr` (+`/usr/local` for from-source installs; usr-merge: /bin → /usr/bin). Users in `/etc/passwd`, hashes in `/etc/shadow`, groups in `/etc/group`; roots uid/gid = 0, real users start from 1000.
- **Permissions**: per file, for user/group/others, rwx. Octal model: r=4 w=2 x=1 (e.g. `755` = rwxr-xr-x). Extra bits: **setuid** (4, runs as owner: `/bin/su` uses `s`), setgid (2), **sticky** (1, /tmp: users can't delete each other's files, `t`).
- File types in mode line: `-` regular, `d` directory, `l` symlink, `p` FIFO, `s` socket, `c`/`b` char/block devices. Paths: `/` absolute vs relative (cwd); `.` and `..`.
- **Inodes**: file metadata without the name (perms, uid, gid, size, timestamps, link count, block pointers). Directory entries = name→inode mappings; hard links = extra entries to same inode (same filesystem); rename keeps inode. Link count 0 → free.
- **File descriptors** (OS level, not stdio): `open(path, O_RDONLY|O_WRONLY|O_RDWR|O_CREAT|O_TRUNC|O_APPEND, mode)` → fd (int) or -1; fd 0/1/2 = std streams; new fds from 3. `close`, `read(fd, buf, count)`, `write`, `lseek` (SEEK_SET/CUR/END). Convert: `fdopen(fd, mode)` → FILE*, `fileno(FILE*)`.
- Ownership: `chmod/fchmod`, `chown(owner, group)` by IDs, `access(F_OK/R_OK/W_OK/X_OK)` checks the real user (important with setuid).
- `stat/fstat/lstat` → `struct stat` (mode, ino, size, uid/gid, timestamps); type macros `S_ISDIR/S_ISREG`.
- Directories: `mkdir/rmdir` (empty only), `chdir`, `getcwd`, `opendir/readdir/closedir` (DIR*/struct dirent*). `*at()` variants (`openat`, `fstatat`) operate relative to a dir fd (AT_FDCWD = cwd).
- `chroot(path)`: change root dir for isolation (needs root, chdir to / after, binaries must exist inside); real containers use namespaces/cgroups.
- Errors: global `errno`; `perror(msg)`, `strerror(errnum)` (not reentrant).
- **Processes**: pid; init/systemd = pid 1; kernel scheduler = pid 0. IPC options: files, streams, argv, exit codes, env vars, shared memory, signals, pipes/FIFOs, sockets.
- **argv**: `int main(int argc, char *argv[])`; `argv[0]` program name (BusyBox and xz/unxz use this!); `argv[argc] == NULL`; shell splits/quotes ($HOME, ~, * globbing, '' blocks expansion). Option parsing with `getopt/getopt_long` (optstring with `:` for args, `optarg`, `optind`, not reentrant, `--` stops parsing).
- Exit: return from main = `exit(code)` (0 = success); `atexit(fn)` cleanup handlers; `_exit` skips handlers. Shell checks: `&&`, `||`, `$?`.
- Env vars: `getenv("HOME")`, `extern char **environ` (KEY=VALUE list). Common: HOME, PATH, TERM, EDITOR, PAGER, LD_LIBRARY_PATH, **LD_PRELOAD**. Set per command: `CC=clang make`, or `export`.
- **exec**: family `execl/execlp/execle/execv/execve/execvp` – l = list of args (NULL-terminated), v = vector, **p** = search PATH, **e** = supply envp; argv[0] must be the program name; **execve is the syscall**; exec replaces the program image entirely; open fds survive (no CLOEXEC).
- **fork()**: copy of the running process (copy-on-write, fast); returns 0 in child, child's pid in parent. Child must `exit()` or you get a forkbomb. **fork-exec** = launching a program; `wait(&status)` / `waitpid` (WNOHANG) reap children, else **zombies**. `WEXITSTATUS` extracts code.
- Redirection: `dup2(oldfd, newfd)` (e.g., dup2 to fd 1 for stdout redirect).
- **pipe(fd[2])**: fd[0] read, fd[1] write; one-way; close unused ends; used across fork.
- PTYs for subprocesses needing a terminal: `posix_openpt`, `grantpt`, `unlockpt`, `ptsname`, `ioctl TIOCSCTTY`, then dup2.
- **Shared memory**: `mmap(NULL, len, PROT_READ|PROT_WRITE, MAP_SHARED|MAP_ANONYMOUS, -1, 0)`; get page size with `sysconf(_SC_PAGESIZE)`; `munmap`.
- **setjmp(env)/longjmp(env, val)**: non-local goto; setjmp returns 0 first, then val on each jump; dangerous, goto-tier reputation.
- **Signals** (`<signal.h>`): `kill(pid, sig)`, `signal(sig, handler)` (old) / **`sigaction`** (preferred, more control). Handlers must be short, async-signal-safe, typically set a `volatile sig_atomic_t` flag. Common signals: SIGINT (^C, Term), SIGTERM (default kill), SIGKILL/SIGSTOP (**cannot be caught/blocked**), SIGSEGV (invalid memory), SIGPIPE (write to broken pipe), SIGCHLD (child died), SIGUSR1/2 (user-defined), SIGWINCH (resize). Default actions: Term/Ign/Core/Stop/Cont.

## 6. Networking

- **FIFOs**: `mkfifo(path, mode)` – named pipe as a file; open blocks until a writer appears; one-way (Windows named pipes are two-way, `\\.\pipe\name`).
- **Sockets**: `socket(family, type, protocol)` → fd. Families: AF_UNIX (local), AF_INET/6 (IPv4/6), AF_NETLINK, others. Types: SOCK_STREAM (TCP, reliable stream), SOCK_DGRAM (UDP, datagrams), SOCK_RAW.
- Client: socket → build struct sockaddr_in → `connect` → read/write → close. Server: socket → `bind(addr)` → `listen(fd, backlog)` → loop `accept` → handle cfd → close. Common: fork or thread per client, or select/poll.
- Addresses: generic `struct sockaddr` castable per family; `sockaddr_un{sun_family, sun_path[108]}` – allow permissions via file (e.g. /run/user/1000/wayland-0), or abstract (leading \0);
  `sockaddr_in{sin_family, sin_port (network order), sin_addr.s_addr}`, `sockaddr_in6` (128-bit address + flowinfo + scope id).
- Byte order: network = big-endian; use `htons/htonl`, `ntohs/ntohl` (h host, n network; s 16-bit, l 32-bit; redundant but documents intent).
- Ports 0–65535; <1024 privileged (well-known ones: SSH 22, DNS 53, HTTP 80, HTTPS 443).
- Address conversion: `inet_aton`/`ntoa` (v4); `inet_pton`/`inet_ntop` (v4+v6); lookup `gethostbyname` (obsolete) / **`getaddrinfo`**.
- Socket options: `setsockopt(fd, SOL_SOCKET, SO_REUSEADDR/SO_REUSEPORT, ...)`; `send/recv` with flags (MSG_DONTWAIT, MSG_PEEK, MSG_WAITALL); `shutdown` (one side); `sendfile`.
- Winsock differences: SOCKET handle not int; WSAStartup/WSACleanup; closesocket; INVALID_SOCKET errors; link ws2_32. Windows 10+ supports AF_UNIX.
- **pthreads** (`<pthread.h>`, link `-lpthread`): `pthread_create(&t, attr, start_routine, arg)`, `pthread_join(t, &retval)`, `pthread_exit(retval)`, `pthread_cancel` (async at cancellation points).
- Sync: `pthread_mutex` (init/destroy, `PTHREAD_MUTEX_INITIALIZER`, lock/trylock/unlock); others: **condition variable** (signal/wait), barrier, rwlock (multiple readers XOR one writer), `pthread_once` (single init), thread-specific data `pthread_key`.
- Thread vs process vs signals: fork copies signal setup; exec resets handled signals; fork keeps only the calling thread; can dedicate one thread to handle signals.
- **select(nfds, read, write, err, timeout)** with FD_ZERO/FD_SET/FD_CLR/FD_ISSET; sets are destroyed on return, refilled each loop; nfds = highest fd + 1. **poll(struct pollfd[], timeout_ms)** is better: uses POLLIN/POLLOUT, returns POLLHUP/POLLERR; timeout 0/-1.
- Modern: epoll (Linux), kqueue (FreeBSD), io_uring (Linux), Overlapped I/O (Windows); libraries libcurl, libevent, libuv.

## 7. Libraries and APIs

- Library forms: objects, **static** (ar archive of .o), **dynamic** (ELF shared objects, actually linked together).
- Linker: matches symbols by name, produces **relocation entries**; PIC → load at any address, memory sharing of pages, ASLR security; the **GOT** lets symbols be looked up relative to the current instruction pointer.
- Formats: a.out (old), COFF, MZ, **PE** (Windows .exe/.dll, contains COFF + MZ header), **ELF** (Unix objects/libs/executables; docs elf(5), tools readelf/nm/objdump). Sections: `.text` code, `.data` initialized data, `.bss` zeroed, `.rodata`.
- **OOP in C**: object = data + methods; method convention = pass the object as the **first argument** (`this`/`self`);
  struct = data container, `typedef struct {...} Foo;`; naming: `Foo_new/Foo_method`, `snake_case`, UPPER_SNAKE for constants;
  public API in the header, private/static in the .c file; opaque type `struct List; typedef struct List List;` hides the layout;
  for a function that mustn't change the object, use `const Foo *`;
- Memory ownership models per API: **borrowed** (don't free, may invalidate next call: getenv/strerror buffer), **returned** (caller owns, must free: strdup/getline), **transferred** (library takes it). Bugs: leak, double free, use after free, dangling pointers. **Never free memory with a different allocator** (different runtimes/heaps on Windows).
- Buffers: caller provides + size (do a sizing call with NULL, then call again) vs library allocates; hybrid: `getline(&buf, &cap, stream)` realloc pattern; customizable allocators (zlib, Lua, SQLite).
- Reentrancy: replace global static state with per-caller state (`_r` variants: `strtok_r(str, delim, &state)`), or a **context object** holding all state; `errno` is thread-local.
- **Polymorphism**: multiple options:
  enum-ish type code in first member (a tag) dispatches manually; union variants struct-compatible layout guaranteed if the shared first member is at the same offset (offsetof).
  Function pointer members = virtual methods; per-type singleton of these pointers = **vtable** (avoid bloat per instance); proxies in the style of GObject; reflection/class objects exist but most programs skip that; `switch` on the tag like a jump table.
- Generics: token pasting `##` to define per-type instances (C11 `_Generic` in a macro dispatches to the right function); `<tgmath.h>`.
- Struct compatibility evolution: add fields only at the end; never change existing types; include a size field as the first member.
- Symbol visibility: default exported in shared objects (clashes); use `-fvisibility=hidden` to hide by default; Windows opposite (`__declspec(dllexport/dllimport)`); export macro switching on _WIN32;
  C++ mangles names (`_Z8List_newi` vs `List_new`): manually wrap the header in `extern "C" { }`.
- Versioning: SemVer MAJOR for ABI breaks; soname `libz.so.1 → libz.so.1.3.1`; NEEDED reads via `readelf -d program`; symbol versions (memcpy@GLIBC_2.14); compile-time version macros (`#if ZLIB_VERNUM < 0x1300 #error`); runtime version functions.
- Deprecation: `__attribute__((deprecated("use X")))`, suffixed replacements (`sqlite3_prepare_v2`).
- Header-only pattern: include guard + define the implementation in only one file (`#ifdef STUFF_IMPLEMENTATION`, users `#define STUFF_IMPLEMENTATION`).
- Runtime loading (`-ldl`): `dlopen(path, RTLD_NOW|RTLD_LAZY)` → `dlsym(handle, "symbol")` cast to the function type; `dlclose`; Win equivalents: LoadLibrary/GetProcAddress.
- **Plugins**: shared library exports a struct of function pointers + api_version (checked before use, like size fields above); loading runs foreign code with full program permissions.
- Loader search order: RPATH → LD_LIBRARY_PATH → RUNPATH → ldconfig cache (/etc/ld.so.conf) → /lib, /usr/lib; RUNPATH `$ORIGIN` for portable layout; `ldd`, LD_DEBUG=libs.
- `LD_PRELOAD`: inject a lib to override symbols (fake time, malloc debugging), original via `dlsym(RTLD_NEXT, "func")`; fails on static/setuid.
- **C is the common language**: its calling convention and struct layout are the FFI target for nearly every language (Python ctypes, C# P/Invoke, Java JNI, Go cgo, Node N-API; binding generators: bindgen, cffi, SWIG).
- Designing an API for bindings: plain functions (macros can't be called), fixed-width types (`int32_t` not `int`), **opaque pointers/handles**, explicit-length buffers (not just NUL-terminated strings), no by-value structs or variadics, error codes instead of exceptions/longjmp, clear ownership of returned memory, callbacks with a `void *user_data` argument (closures don't exist in C).

- Targets: speed, binary size, memory usage (C wins because it compiles close to metal).
- Machine model: registers >> memory; aligned accesses; caches make memory locality critical; branch prediction (spectre/meltdown note).
- Cost ladder: bitwise = additive < multiply < **divide (10×)** < FP; memory accesses dominate.
- Bit hacks: `x << n` = ×2ⁿ, `x >> n` = /2ⁿ, `x & ((1<<n)-1)` = mod 2ⁿ, `(x + n-1)/n * n` = round up to multiple ((1<<n)-1 = mask); compiler already does most → prefer readable arithmetic.
- Prefer clear code over trick swaps (XOR swap destroys ILP, pipeline); use temporaries.
- Unrolling: process multiple elements per loop iteration (by 4 or 8) + remainder loop; Duff's device = switch-inside-do-while throughput trick.
- Coroutines in C via static `__LINE__` + switch (poor man's async/generator); compilers do better.
- `-march=native` / `-mtune=` for hardware-specific code; -msse4 etc. for wider instruction sets;
- Architectures: x86_64 (CISC, variable instruction length), ARM aarch64 (fixed 32-bit instructions, RISC), RISC-V (base = integer only), WASM (virtual arch).
- CISC vs RISC: RISC = separate load / operate / store, simpler decode; CISC (x86) can compute directly on memory.
- Inline asm via `asm("..." : outputs : inputs : clobbers)`, or full .S assembly files linked with C.
- **WASM**: stack-based sandboxed VM/bytecode, module = imports/exports + linear memory; compiled via Emscripten/Clang/Zig for wasm32-wasi; runs in browsers and runtimes (Wasmtime); WASI = system interface outside the browser; sandboxing, slower than native.
- **SIMD**: process vectors of smaller data at once (one instruction, multiple data).
  MMX 64 / **SSE 128** / AVX 256 / AVX-512; ARM Neon 128; RISC-V vector extension;
  intrinsics `<immintrin.h>` (`__m128i`, `_mm_add_epi16`), ARM `<arm_neon.h>`, GCC vector extension `__attribute__((vector_size(N)))`;
  can beat plain C for memcpy-style loops, memory-bandwidth-bound mostly.
- Optimization flags: `-O0` (default) `-O2` (go-to **-O2**), `-O3` (may increase size), `-Os`, `-Ofast`/`-ffast-math` (non-standard float behavior), `-flto` (link-time opt), `-funroll-loops`.
- Warnings: **`-Wall -Wextra -Wpedantic`**, `-Werror`, `-Wno-*`.
- **volatile**: reads/writes must not be optimized away or reordered; for MMIO registers, signal handlers (`volatile sig_atomic_t`).
- **_Atomic / `<stdatomic.h>`**: indivisible read-modify-write; solves two threads doing `balance -= amt` corruption.
- `assert(x)` (runtime; `#define NDEBUG` disables for release); C23 `static_assert(cond, msg)` (compile-time).
- **UB examples**: out-of-bounds access, null deref, signed overflow, division by zero, data races, invalid free, shifting by >= width, strict aliasing violations; UB = the compiler assumes it never happens; write portable, well-defined code; sanitizers/clippy-style tools help (UBSan catches violations at runtime).