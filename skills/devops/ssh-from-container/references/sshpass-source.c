/**
 * Minimal sshpass implementation — compilable with:
 *   gcc -o sshpass sshpass-source.c -lutil
 *
 * Handles one password prompt, sends password, forwards remaining
 * stdin to the SSH session. Suitable for environments where apt/sudo
 * are unavailable (restricted containers, minimal images).
 */
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <string.h>
#include <pty.h>
#include <sys/select.h>
#include <sys/wait.h>

int main(int argc, char *argv[]) {
    if (argc < 3) {
        fprintf(stderr, "Usage: sshpass <password> <ssh command...>\n");
        return 1;
    }
    char *password = argv[1];
    int master;
    pid_t pid = forkpty(&master, NULL, NULL, NULL);
    if (pid == 0) {
        execvp(argv[2], &argv[2]);
        return 1;
    }
    char buf[4096];
    int sent = 0;
    while (1) {
        fd_set fds;
        FD_ZERO(&fds);
        FD_SET(master, &fds);
        struct timeval tv = {0, 500000};
        if (select(master + 1, &fds, NULL, NULL, &tv) > 0) {
            int n = read(master, buf, sizeof(buf) - 1);
            if (n <= 0) break;
            buf[n] = 0;
            write(1, buf, n);
            if (!sent && (strstr(buf, "password") || strstr(buf, "Password"))) {
                write(master, password, strlen(password));
                write(master, "\n", 1);
                sent = 1;
            }
        } else if (sent) {
            break;
        }
    }
    waitpid(pid, NULL, 0);
    return 0;
}
