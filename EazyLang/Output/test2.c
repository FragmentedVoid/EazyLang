#include <stdio.h>

int main() {
    int x = 4;
    int y = 10;
    int v = 2;
    double z = 2.5;
    printf("%d\n", x + y);
    printf("%f\n", x + z);
    printf("%d\n", x * y);
    printf("%f\n", (double)y / (double)x);
    printf("%f\n", (double)x / (double)z);
    printf("%f\n", (double)x / (double)v);
    printf("%d\n", (x + 16) * y);
    printf("Hello World\n");
    char word1[256] = "bing";
    char word2[256] = " chilling";
    printf("%s\n", word1);
    char _ez_tmp[512];
    snprintf(_ez_tmp, sizeof(_ez_tmp), "%s%s", word1, word2);
    printf("%s\n", _ez_tmp);
    return 0;
}
