/* The same through openat2 with one of its two flags that keep a path below a folder. */
#include <errno.h>
#include <fcntl.h>
#include <linux/openat2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/syscall.h>
#include <unistd.h>
static int door(int dir, const char *p, unsigned long long flags, unsigned long long resolve) {
    struct open_how how = {.flags = flags | O_CLOEXEC, .mode = flags & O_CREAT ? 0600 : 0, .resolve = resolve};
    return syscall(SYS_openat2, dir, p, &how, sizeof how);
}
int main(int n, char **a) {
    static char line[1 << 16], self[64], at[1 << 16];
    unsigned long long resolve = !strcmp(a[1], "RESOLVE_BENEATH") ? RESOLVE_BENEATH : !strcmp(a[1], "RESOLVE_IN_ROOT") ? RESOLVE_IN_ROOT : 0;
    if (!resolve) return 2;
    int dir = open(a[2], O_PATH | O_DIRECTORY);
    if (dir < 0) return 3;
    while (fgets(line, sizeof line, stdin)) {
        line[strcspn(line, "\n")] = 0;
        char *rel = line + strlen(a[2]);
        while (*rel == '/') rel++;
        if (!*rel) rel = ".";
        const char *end = "there";
        int fd = door(dir, rel, O_PATH, resolve);
        if (fd < 0 && errno == ENOENT) {
            end = "new";
            fd = door(dir, rel, O_CREAT | O_WRONLY, resolve);
        }
        if (fd < 0) { printf("refused\t%s\n", strerrorname_np(errno)); continue; }
        snprintf(self, sizeof self, "/proc/self/fd/%d", fd);
        ssize_t k = readlink(self, at, sizeof at - 1);
        if (k < 0) return 4;
        at[k] = 0;
        close(fd);
        if (*end == 'n' && unlink(at)) return 5;
        printf("%s\t%s\n", end, at);
    }
}
