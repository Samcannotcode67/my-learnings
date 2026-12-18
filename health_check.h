#ifndef HEALTH_CHECK_H
#define HEALTH_CHECK_H
struct ServiceReport {
    char serviceName[24];
    int is_healthy;
};
void print_service_report(const struct ServiceReport *report);
#endif