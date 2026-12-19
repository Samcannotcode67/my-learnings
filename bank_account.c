#include <stdio.h>
#include "bank_account.h"
void deposit_funds(struct BankAccount *acc, long amount) {
    if (acc == NULL) {
        return;
    }
    if (amount <= 0) {
        printf("Deposit Rejcted! Please enter an amount\n");
        return;
    }
    else {
        acc->balance += amount;
        printf("Deposited $%ld to %s\n", amount, acc->Owner);
    }
}
void print_account(const struct BankAccount *acc) {
    if (acc == NULL) {
        return;
    }
    printf("Account %s | Balance: $%ld\n", acc->Owner, acc->balance);
        
    }