#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <unistd.h>
#include <pthread.h>
#include <fcntl.h>

#define OFF_ACT_ID               0xA6B2C0
#define OFF_CURRENT_STAGE_FOLDER 0xA6B2E0
#define OFF_STAGE_LIST_POS       0xA6B3E0
#define OFF_ACTIVE_STAGE_LIST    0xA6B3E4
#define OFF_STAGE_MINUTES        0xA6B3E8
#define OFF_STAGE_SECONDS        0xA6B3EC
#define OFF_STAGE_MODE           0xA6B460

static uintptr_t get_base_addr(void) {
    FILE *f = fopen("/proc/self/maps", "r");
    if (!f) return 0;
    char line[512];
    uintptr_t base = 0;
    while (fgets(line, sizeof(line), f)) {
        if (strstr(line, "RSDKv3")) {
            sscanf(line, "%lx-", &base);
            break;
        }
    }
    if (base == 0) {
        rewind(f);
        if (fgets(line, sizeof(line), f)) {
            sscanf(line, "%lx-", &base);
        }
    }
    fclose(f);
    return base;
}

static void *monitor_thread(void *arg) {
    (void)arg;
    uintptr_t base = get_base_addr();
    if (!base) return NULL;

    while (1) {
        char folder[33] = {0};
        const char *src_folder = (const char *)(base + OFF_CURRENT_STAGE_FOLDER);
        memcpy(folder, src_folder, 32);
        folder[32] = '\0';

        // Limpiar caracteres no imprimibles por si está vacío o en transición
        for (int i = 0; folder[i] != '\0'; i++) {
            if (folder[i] < 32 || folder[i] > 126) {
                folder[i] = '\0';
                break;
            }
        }

        int32_t act_id = *(volatile int32_t *)(base + OFF_ACT_ID);
        int32_t list_pos = *(volatile int32_t *)(base + OFF_STAGE_LIST_POS);
        int32_t active_list = *(volatile int32_t *)(base + OFF_ACTIVE_STAGE_LIST);
        int32_t mins = *(volatile int32_t *)(base + OFF_STAGE_MINUTES);
        int32_t secs = *(volatile int32_t *)(base + OFF_STAGE_SECONDS);
        int32_t mode = *(volatile int32_t *)(base + OFF_STAGE_MODE);

        // Escapar comillas o barras si existieran
        char safe_folder[65] = {0};
        int j = 0;
        for (int i = 0; folder[i] != '\0' && j < 60; i++) {
            if (folder[i] == '"' || folder[i] == '\\') {
                safe_folder[j++] = '\\';
            }
            safe_folder[j++] = folder[i];
        }

        const char *tmp_path = "/tmp/rsdk_state.tmp";
        const char *final_path = "/tmp/rsdk_state.json";
        FILE *out = fopen(tmp_path, "w");
        if (out) {
            fprintf(out,
                "{\"folder\":\"%s\",\"act_id\":%d,\"stage_list_pos\":%d,"
                "\"active_stage_list\":%d,\"minutes\":%d,\"seconds\":%d,\"stage_mode\":%d}\n",
                safe_folder, act_id, list_pos, active_list, mins, secs, mode
            );
            fclose(out);
            rename(tmp_path, final_path);
        }

        usleep(500000); // 0.5 segundos
    }
    return NULL;
}

__attribute__((constructor))
static void init_rpc_reader(void) {
    pthread_t th;
    pthread_create(&th, NULL, monitor_thread, NULL);
    pthread_detach(th);
}
