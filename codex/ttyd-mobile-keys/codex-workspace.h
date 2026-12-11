/* Bounded local bridge: no file reads or command execution in the root ttyd process. */
#ifndef CODEX_HA_WORKSPACE_H
#define CODEX_HA_WORKSPACE_H
#include <sys/socket.h>
#include <sys/un.h>
#include <poll.h>
#include <time.h>
#include <errno.h>
#include <unistd.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#define CODEX_WORKSPACE_REQUEST '8'
#define CODEX_WORKSPACE_REPLY '8'
#define CODEX_WORKSPACE_ERROR '9'
#define CODEX_WORKSPACE_REQ_MAX 4096u
#define CODEX_WORKSPACE_RES_MAX (512u * 1024u)
#define CODEX_STT_REQUEST 'A'
#define CODEX_STT_REPLY 'A'
#define CODEX_STT_ERROR 'B'
#define CODEX_STT_REQ_MAX (34u + 64u + 16000u * 2u * 60u)

static long long codex_ws_now_ms(void) {
  struct timespec ts;
  if (clock_gettime(CLOCK_MONOTONIC, &ts) != 0) return 0;
  return (long long)ts.tv_sec * 1000 + ts.tv_nsec / 1000000;
}

static int codex_ws_wait(int fd, short events, long long deadline) {
  for (;;) {
    long long remain = deadline - codex_ws_now_ms();
    if (remain <= 0) return -1;
    struct pollfd p = { .fd = fd, .events = events };
    int result = poll(&p, 1, (int)remain);
    if (result < 0 && errno == EINTR) continue;
    if (result <= 0 || (p.revents & (POLLERR | POLLNVAL))) return -1;
    if (p.revents & (events | POLLHUP)) return 0;
  }
}

/* Called only after ttyd authentication and process creation. Hard deadline:
 * a stalled helper cannot indefinitely block the terminal event loop. */
static size_t codex_local_query(const char *path, size_t max_request,
                                const unsigned char *request, size_t length,
                                unsigned char *out, size_t capacity) {
  struct sockaddr_un addr = {0};
  if (!path || !*path || strlen(path) >= sizeof(addr.sun_path) ||
      !request || length == 0 || length > max_request ||
      capacity < CODEX_WORKSPACE_RES_MAX + 1) return 0;
  int fd = socket(AF_UNIX, SOCK_STREAM | SOCK_CLOEXEC | SOCK_NONBLOCK, 0);
  if (fd < 0) return 0;
  addr.sun_family = AF_UNIX;
  memcpy(addr.sun_path, path, strlen(path) + 1);
  long long deadline = codex_ws_now_ms() + 1000;
  size_t used = 0;
  if (connect(fd, (struct sockaddr *)&addr, sizeof(addr)) != 0) {
    if (errno != EINPROGRESS && errno != EAGAIN) goto fail;
    if (codex_ws_wait(fd, POLLOUT, deadline) != 0) goto fail;
    int err = 0;
    socklen_t sz = sizeof(err);
    if (getsockopt(fd, SOL_SOCKET, SO_ERROR, &err, &sz) != 0 || err) goto fail;
  }
  for (size_t sent = 0; sent < length;) {
    if (codex_ws_wait(fd, POLLOUT, deadline) != 0) goto fail;
    ssize_t n = send(fd, request + sent, length - sent, MSG_NOSIGNAL);
    if (n < 0 && (errno == EINTR || errno == EAGAIN || errno == EWOULDBLOCK)) continue;
    if (n <= 0) goto fail;
    sent += (size_t)n;
  }
  if (shutdown(fd, SHUT_WR) != 0) goto fail;
  while (used < capacity) {
    if (codex_ws_wait(fd, POLLIN, deadline) != 0) goto fail;
    ssize_t n = recv(fd, out + used, capacity - used, 0);
    if (n < 0 && (errno == EINTR || errno == EAGAIN || errno == EWOULDBLOCK)) continue;
    if (n < 0) goto fail;
    if (n == 0) break;
    used += (size_t)n;
  }
  if (used == 0 || used > CODEX_WORKSPACE_RES_MAX) goto fail;
  close(fd);
  return used;
fail:
  close(fd);
  return 0;
}
static size_t codex_workspace_query(const unsigned char *request, size_t length,
                                    unsigned char *out, size_t capacity) {
  return codex_local_query(getenv("CODEX_WORKSPACE_SOCKET"), CODEX_WORKSPACE_REQ_MAX,
                           request, length, out, capacity);
}

static size_t codex_stt_query(const unsigned char *request, size_t length,
                              unsigned char *out, size_t capacity) {
  return codex_local_query(getenv("CODEX_STT_SOCKET"), CODEX_STT_REQ_MAX,
                           request, length, out, capacity);
}
#endif
