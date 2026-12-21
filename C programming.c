#include "stdio.h"
#include <stdlib.h>
#include <time.h>
#include <string.h>

// day 1 hands on exercise
void day1_exercise(void) {
    int age = 20;
    double height = 5.9;
    printf("I am %d years old and my height is %lf. \n", age, height);
}

// day 2 hands on exercise

void day2_exercise(void) {
    double bill = 45.00;
    double tip = bill * 0.20;
    double total = bill + tip;
    printf("the total bill is %lf. \n", total);
}

//day 3 hands on exercise
void day3_exercise(void) {
    int current_age;
    printf("Enter your current age: ");
    scanf("%d", &current_age);
    int future_age = current_age + 10;
    printf("In 10 years you will be %d years old. \n", future_age);
}

//day 4 hands on exercise
void day4_exercise(void) {
    int secret_number = 7;
    int user_guess;
    printf("Enter your guess: ");
    scanf("%d", &user_guess);
    if (user_guess == secret_number) {
        puts("You have guessed the numebr");
    }
    else if (user_guess < secret_number) {
            puts("Your guess is too low");
        } 
    else {
            puts("Your guess is too high");
        }
}

//day 5 hands on exercise
void day5_exercise(void) {
    for (int i = 10; i> 0; --i) {
        printf("T-minus %d seconds \n", i);
    }
}

//day 6 hands on exercise

void day6_exercise(void) {
    srand(time(NULL));
    int loot_roll = (rand() % 100) + 1; // rand() % amount of numbers + starting numbers
    printf("You rolled %d! \n", loot_roll);
    if (loot_roll > 90) {
        puts("You found a legendary sword");
    }
    else if (loot_roll > 50) {
        puts("You have found a rare shield!");
    }
    else {
        puts("You have found a common potion");
    }
}
// day 7 mini project
void day7_exercise(void) {
    srand(time(NULL));
    int playerHP = 50;
    int bossHP = 50;
    int Action;
    while (playerHP > 0 && bossHP > 0) {
        printf("Type 1 to attack, 2 to heal: \n");
        scanf("%d", &Action);
        if (Action == 1) {
            int attack = (rand() % 11) + 5;
            bossHP -= attack;
            printf("Damage dealt: %d BossHealth remaining: %d. \n", attack, bossHP);
        }
        if (Action == 2) {
            int heal = (rand() % 11) + 10;
            playerHP += heal;
            printf("Healed: %d health! HP: %d. \n", heal, playerHP);
        }
        if (bossHP > 0) {
            int bossAttack = (rand() % 11) + 5;
            playerHP -= bossAttack;
            printf("Boss Dealt %d damage! Health remaining: %d. \n",bossAttack, playerHP);
        }
    }
    if (playerHP > 0 && bossHP <= 0) {
        puts("You have won!");
    }
    else {
        puts("you have lost!");
    }
}

//day 8 hands on exercise
void day8_exercise(void) {
    int top_scores[3] = {7, 11, 30};
    for (int i = 0; i < 3; ++i) {
        printf("Rank %d: %d points \n", i + 1, top_scores[i]);
    }
}

//day 9 theory practice
void string_memo(void) {
    char secret[] = "Dragon";
    char guess[20];
    scanf("%19s", guess);
    
}
//day 9 hands on exercise
void day9_exercise(void) {
    char hero_name[20];
    char password[20];
    scanf("%19s", hero_name);
    scanf("%19s", password);
    if (strcmp(password, "phoenix") == 0) {
        printf("Welcome to the guild, %s! (Name Length: %zu) \n", hero_name, strlen(hero_name));
    }
    else {
        puts("Access denied");
    }
}

//day 10 hands on exercise
void day10_exercise(void) {
    int player_gold = 100;
    int *cursed_amulet = &player_gold;
    printf("Starting gold: %d \n", player_gold);
    *cursed_amulet = 0;
    printf("player_gold: %d \n", player_gold);
}

// day 11 hands on exercise
void day11_exercise(void) {
    int treasure_trail[4] = {
        50, 150, 300, 500
    };
    int *tracker = treasure_trail;
    for (int i = 0; i < 4; ++i) {
        printf("Step %d reveals %d gold \n", i + 1, *(tracker + i));
    }
}

//day 12 hands on exercise
struct Hero{ 
    char name[20];
    int hp;
    int level;
};
void day12_exercise(void) {
    struct Hero player = { .name = "Steve", .level = 1, .hp = 100};
    printf(" Hero: %s | level: %d | hp: %d \n", player.name, player.level, player.hp);
    struct Hero *hero_ptr = &player;
    hero_ptr->level += 1;
    hero_ptr->hp += 25;
    printf("Hero: %s | level: %d | hp: %d \n", player.name, player.level, player.hp);
}

// day 13 hands on exercise 1
enum ClassType {
        FIGHTER,
        WITCH,
        ROUGUE
    };
void day13_1_exercise(void) {
    struct PartyMember {
        char Name[20];
        enum ClassType role;
        int hp;
    };

    struct PartyMember party[3] = {
        {
            .Name = "Aria", 
            .role = WITCH, 
            .hp = 80
        },
        {
            .Name = "Bram",
            .role = FIGHTER,
            .hp = 140
        },
        {
            .Name = "Nyx",
            .role = ROUGUE,
            .hp = 100
        }
    };
    for (int i = 0; i < 3; ++i) {
        printf("%s has %d HP \n", party[i].Name, party[i].role);
    }
}

// day 13 hands on exercise 2
enum HeroClass {
    WARRIOR,
    MAGE,
    ARCHER
};
void day13_2_exercise(void) {
    struct GuildMember {
        char Name[20];
        enum HeroClass role;
        int hp;
    };
    struct GuildMember roster[3] = {
        {
            .Name = "Bob",
            .role = WARRIOR,
            .hp = 100
        },
        {
            .Name = "Sam",
            .role = MAGE,
            .hp = 140
        },
        {
            .Name = "Max",
            .role = ARCHER,
            .hp = 80
        }
    };
    for (int i = 0; i < 3; ++i) {
        printf("MEMBER: %s | HP: %d \n", roster[i].Name, roster[i].hp);
        if (roster[i].hp < 100) {
            roster[i].hp += 20;
            printf(" -> healed %s to %d HP! \n", roster[i].Name, roster[i].hp);
        }
    }
}

//day 14 hands on exercise
enum ServiceStatus {
    ONLINE,
    DEGRADED,
    OFFLINE
};
struct ServerNode {
    char hostname[20];
    enum ServiceStatus status;
    int cpu_load;
};
void rebalance_node(struct ServerNode *node, int reduction) {
    node->cpu_load -= reduction;
    if (node->cpu_load < 0) {
        node->cpu_load = 0;
    }
    if (node->cpu_load < 75) {
        node->status = ONLINE; 
        printf("[balanced] %s -> cpu: %d%% \n", node->hostname, reduction);
    }
}

void day14_exercise(void) {
    srand(time(NULL));
    struct ServerNode cluster[3] = {
       {
        .hostname = "api-01",
        .status = ONLINE,
        .cpu_load = 40
       },
       {
        .hostname = "db-01",
        .status = ONLINE,
        .cpu_load = 40
       },
       {
        .hostname = "auth-01",
        .status = ONLINE,
        .cpu_load = 40
       }
    };
    for (int cycle = 1; cycle <=3; ++cycle) {
        int idx = rand() % 3;
        int spike = (rand() % 26) + 20;
        cluster[idx].cpu_load += spike;
        if (cluster[idx].cpu_load > 100) {
            cluster[idx].cpu_load = 100;
        }
        if (cluster[idx].cpu_load >= 90) {
            cluster[idx].status = OFFLINE;
        }
        else if (cluster[idx].cpu_load >= 75) {
            cluster[idx].status = DEGRADED;
        }
        else {
            cluster[idx].status = ONLINE;
        }
        printf("[Cycle %d] Traffic spike +%d%% on %s (cpu: %d%%) \n", cycle, spike, cluster[idx].hostname, cluster[idx].cpu_load);
        char choice[10];
        printf("\n Run cluster load-balancer (yes/no)");
        scanf("%9s",choice);
        if (strcmp(choice, "yes") == 0) {
            for (int i = 0; i < 3; ++i) {
                rebalance_node(&cluster[i],20);
            }
        }
    }
            int healthy_nodes = 0;
            printf("\n--- Final Cluster Status ---\n");
            for (int i = 0; i < 3; ++i) {
                printf("Node: %s | Final CPU: %d%%\n", cluster[i].hostname, cluster[i].cpu_load);
                if (cluster[i].status == ONLINE) {
                    healthy_nodes += 1;
                }
            }
            printf("SLA REPORT: %d/3 nodes healthy.\n", healthy_nodes);
}
    
//day 15 hands on exercise
void day15_exercise(void) {
    long balance = 1000;
    char input[50];
    printf("Current balance: $%ld\nEnter transfer amount: ", balance);
    if (fgets(input, sizeof(input), stdin) == NULL) {
        printf("Input Error\n");
        return;
    }
    char *end_ptr;
    long amount = strtol(input, &end_ptr, 10);
    if (end_ptr == input || (*end_ptr != '\n' && *end_ptr != '\0')) {
        printf("Transaction rejected: Not a valid whole number \n");
    }
    else if (amount <= 0 || amount > balance) {
        printf("Transaction Rejected: Amount ust be between $1 and $%ld\n", balance);
    }
    else {
        balance -= amount;
        printf("Transaction successful! New balance: $%ld\n", balance);
    }
}

//day 16 hands on exercise
struct Transaction {
    char sender[20];
    char receiver[20];
    long amount;
};
void format_receipt(const struct Transaction *tx, char *out_buf, size_t buf_size) {
    int written = snprintf(out_buf, buf_size, "TX: %s -> %s ($%ld)", tx->sender, tx->receiver, tx->amount);
    if (written < 0 || (size_t)written >= buf_size) {
        printf("[Warning] Receipt was truncated \n");
    }
}
void day16_exercise(void) {
    const long MAX_TRANSFER = 5000;
    struct Transaction payment = {
        .sender = "Alice",
        .receiver = "Bob",
        .amount = 1250
    };
    if (payment.amount > MAX_TRANSFER) {
        printf("Blocked: Exceeds daily limit of $%ld\n", MAX_TRANSFER);
        return;
    }
    char receipt[64];
    format_receipt(&payment, receipt, sizeof(receipt));
    printf("Audit log: %s\n", receipt);
}
// day 17 hands on exercise
void day17_exercise(void){
    char input[50];
    printf("How many servers do you want to benchmark?\n");
    if (fgets(input, sizeof(input), stdin) == NULL) {
        printf("Invalid Server count\n");
        return;
    }
    
    char *endptr;
    long count = strtol(input, &endptr, 10);
    if (endptr == input || (*endptr != '\n' && *endptr != '\0') || count < 1 || count > 100) {
        printf("Invalid server count \n");
        return;
    }
    long *latencies = malloc((size_t)count * sizeof *latencies);
    if (latencies == NULL) {
        printf("Memory Allocation failed\n");
        return;
    }
    for (int i = 0; i < count; ++i) {
       latencies[i] = (i + 1) * 15;
       printf("Server #%d response time: %ld ms\n", i + 1, latencies[i]); 
    }
    free(latencies);
    latencies = NULL;
}
// day 17 bonus exercise
void day17_bonus_exercise(void) {
    printf("How many days of sales you wish to track? \n");
    char input[50];
    if (fgets(input, sizeof(input), stdin) == NULL) {
        printf("Invalid number\n");
        return;
    }

    char *endpntr;
    long days = strtol(input, &endpntr, 10);
    if (endpntr == input || (*endpntr != '\n' && *endpntr != '\0') || days < 1 || days > 30) {
        printf("Invalid number of days \n");
        return;
    }
    long *sales = malloc((size_t)days * sizeof *sales);
    if (sales == NULL)
    {
        printf("Memory allocation failed. \n");
        return;
    }
    long total_sales = 0;
    for (int i = 0; i < days; ++i) {
        sales[i] = (i + 1) * 100;
        total_sales += sales[i];
        printf("Day %d sales: $%ld. \n", i + 1, sales[i]);
    }
    printf("Total revenue: $%ld. \n", total_sales);
    printf("Average daily revenue: $%ld.\n", total_sales/days);
    free(sales);
    sales = NULL;
}
// day 18 hands on exercise
void day18_exercise(void) {
    char message[100];
    printf("Enter log audit entry: \n");
    if (fgets(message, sizeof(message), stdin) == NULL) {
        printf("Input error \n");
        return;
    }
    FILE *log_file = fopen("audit_log.txt", "a");
    if (log_file == NULL) {
        printf("could not open file \n");
        return;
    }
    fprintf(log_file, "[AUDIT] %s", message);
    if (fclose(log_file) != 0) {
        printf("Failed to close file. Please try again\n");
    }
    else {
        printf("Entry saved to audit_log.txt \n");
    }
}
// day 19 hands on exercise
void day19_exercise(void) {
    FILE *log_file = fopen("audit_log.txt", "r");
    if (log_file == NULL) {
        printf("Could not read audit_log.txt. Please run day 18 first!\n");
        return;
    }
    char line[128];
    int line_number = 0;
    printf("\n---- Saved Audit Logs ----\n");
    while (fgets(line, sizeof(line), log_file) != NULL) {
        ++line_number;
        printf("%d: %s", line_number, line);
    }
    if (ferror(log_file)) {
        printf("Error: something went wrong while reading the file\n");
    }
    fclose(log_file);
    printf("Total lines read: %d\n", line_number);
}
// day 20 hands on exercise
#include "health_check.h"
void day20_exercise(void) {
    struct ServiceReport api = {
        .serviceName = "Payement-API",
        .is_healthy = 1
    };
    struct ServiceReport worker = {
        .serviceName = "Auth-worker",
        .is_healthy = 0
    };
    print_service_report(&api);
    print_service_report(&worker);
}
//day 20 bonus exercise
#include "bank_account.h"
void day20_bonus_exercise(void) {
    struct BankAccount my_acc = {
        .Owner = "Alice",
        .balance = 500
    };
    print_account(&my_acc);
    deposit_funds(&my_acc, 250);
    deposit_funds(&my_acc, -50);
    print_account(&my_acc);
}
//day 21 hands on exercise
enum TxStatus {
    TX_PENDING,
    TX_APPROVED,
    TX_DECLINED,
    TX_REFUNDED
};
struct PaymentRecord {
    long id;
    long amount;
    enum TxStatus status;
};
void print_payment(const struct PaymentRecord *p) {
    if (p == NULL) {
        return;
    }
    printf("Payment #%ld (%ld) Status: ", p->id, p->amount);
    switch (p->status) {
        case TX_PENDING:
            printf("PENDING\n");
            break;
        case TX_APPROVED:
            printf("APPROVED\n");
            break;
        case TX_DECLINED:
            printf("DECLINED\n");
            break;
        case TX_REFUNDED:
            printf("REFUNDED\n");
            break;
        default:
            puts("UNKNOWN");
            break;
    }
}
void day21_exercise(void) {
    struct PaymentRecord records[3] = {
        {.id = 101, .amount = 250, .status = TX_APPROVED},
        {.id = 102, .amount = 90, .status = TX_PENDING},
        {.id = 103, .amount = 5000, .status = TX_DECLINED}
    };
    for (int i = 0; i < 3; ++i) {
        print_payment(&records[i]);
    }
}
// day 22 hands on exercise
typedef enum {
    EVENT_ERROR,
    EVENT_LATENCY
} EventKind;
typedef union {
    int error_code;
    long latency_ms;
} EventData;
typedef struct {
    char service[24];
    EventKind kind;
    EventData data;
} ServerEvent;
void print_event(const ServerEvent *ev) {
    if (ev == NULL) {
        return;
    }
    printf("[%s]\n", ev->service);
    switch(ev->kind) {
        case EVENT_ERROR:
            printf("Error code %d\n", ev->data.error_code);
            break;
        case EVENT_LATENCY:
            printf("Latency: %ld ms\n", ev->data.latency_ms);
            break;
        default:
            printf("Unknown Event type\n");
            break;
    }
}
void day22_exercise(void) {
    ServerEvent e1 = {
        .service = "Auth-API",
        .kind = EVENT_ERROR,
        .data.error_code = 503
    };
    ServerEvent e2 = {
        .service = "Payement-DB",
        .kind = EVENT_LATENCY,
        .data.latency_ms = 42
    };
    print_event(&e1);
    print_event(&e2);
}
//day 23 hands on exercise
typedef long (*FeeStratergy)(long amount);
long flat_fee(long amount) {
    (void)amount;
    return 5;
}
long percent_fee(long amount) {
    return amount / 10;
}
void process_payment(long amount, FeeStratergy calc_fee) {
    if (calc_fee == NULL) {
        printf("ERROR: No fee stratergy set\n");
        return;
    }
    long fee = calc_fee(amount);
    printf("Amount: $%ld | Fee: $%ld | Total: $%ld\n", amount, fee, amount + fee);
}

void day23_exercise(void) {
    process_payment(100, flat_fee);
    process_payment(100, percent_fee);
    process_payment(100, NULL);
}
//day 24 hands on exercise
void day24_exercise(void) {
    size_t initial_count = 2;
    long *latencies = malloc(initial_count * sizeof *latencies);
    if (latencies == NULL) {
        printf("Initial Allocation failed\n");
        return;
    }
    latencies[0] = 20;
    latencies[1] = 35;
    size_t new_count = 4;
    long *temp = realloc(latencies, new_count * sizeof *latencies);
    if (temp == NULL ) {
        printf("Reallocation failed\n");
        free(latencies);
        return;
    }
    latencies = temp;
    latencies[2] = 50;
    latencies[3] = 18;
    for (size_t i = 0; i < new_count; ++i) {
        printf("SERVER #%zu latency: %ld ms\n", i + 1, latencies[i]);
    }
    free(latencies);
    latencies = NULL;
}
// master menu
int main(void) {
    int choice;
    printf("\n---EXERCISE ID---\n");
    puts("1: Day 1");
    puts("2: Day 2");
    puts("3: Day 3");
    puts("4: Day 4");
    puts("5: Day 5");
    puts("6: Day 6");
    puts("7: Day 7");
    puts("8: Day 8");
    puts("9: Day 9");
    puts("10: Day 10");
    puts("11: Day 11");
    puts("12: Day 12");
    puts("13: Day 13.1");
    puts("14: Day 13.2");
    puts("15: Day 14");
    puts("16: Day 15");
    puts("17: Day 16");
    puts("18: Day 17");
    puts("19: Day 17.2");
    puts("20: Day 18");
    puts("21: Day 19");
    puts("22: Day 20");
    puts("23: Day 20.2");
    puts("24: Day 21");
    puts("25: Day 22");
    puts("26: Day 23");
    puts("27: Day 24)");
    printf("Please enter the exercise ID you wish to view: \n");
    scanf("%d", &choice);
    getchar();

    switch(choice) {
        case 1:
            day1_exercise();
            break;
        case 2:
            day2_exercise();
            break;
        case 3:
            day3_exercise();
            break;
        case 4:
            day4_exercise();
            break;
        case 5:
            day5_exercise();
            break;
        case 6:
            day6_exercise();
            break;
        case 7:
            day7_exercise();
            break;
        case 8:
            day8_exercise();
            break;
        case 9:
            day9_exercise();
            break;
        case 10:
            day10_exercise();
            break;
        case 11:
            day11_exercise();
            break;
        case 12:
            day12_exercise();
            break;
        case 13:
            day13_1_exercise();
            break; 
        case 14:
            day13_2_exercise();
            break;
        case 15:
            day14_exercise();
            break;
        case 16:
            day15_exercise();
            break;
        case 17:
            day16_exercise();
            break;
        case 18:
            day17_exercise();
            break;
        case 19:
            day17_bonus_exercise();
            break;
        case 20:
            day18_exercise();
            break;
        case 21:
            day19_exercise();
            break;
        case 22:
            day20_exercise();
            break;
        case 23:
            day20_bonus_exercise();
            break;
        case 24:
            day21_exercise();
            break;
        case 25:
            day22_exercise();
            break;
        case 26:
            day23_exercise();
            break;
        case 27:
            day24_exercise();
            break;
        
        default:
            puts("Invalid Choice");
            break;
    }
    return 0;
}