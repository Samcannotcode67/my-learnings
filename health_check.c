#include <stdio.h>
#include "health_check.h"
void print_service_report(const struct ServiceReport *report) {
    if (report == NULL) {
        return;
    }
    if (report->is_healthy == 1) {
        printf("[OK] %s: operational\n", report->serviceName);
    } else {
        printf("[ALERT] %s: Service down!\n", report->serviceName);
    }
}