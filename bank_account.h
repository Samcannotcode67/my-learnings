#ifndef BANK_ACCOUNT_H
#define BANK_ACCOUNT_H
struct BankAccount {
    char Owner[20];
    long balance;
};
void deposit_funds(struct BankAccount *acc, long amount);
void print_account(const struct BankAccount *acc);
#endif