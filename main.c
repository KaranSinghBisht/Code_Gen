#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "rv_instruction.h"

static void yaml_print_escaped(const char *key, const char *val) {
    putchar('\n');            
    printf("%s: \"", key);
    for (const char *p = val; *p; ++p) {
        if (*p == '\\' || *p == '"' ) putchar('\\');
        putchar(*p);
    }
    puts("\"");
}

void emit_yaml() {
    printf("# Generated YAML from C header\n");
    printf("$schema: \"inst_schema.json#\"\n");
    printf("kind: instruction\n");

    yaml_print_escaped("name",        rv_instruction.name);
    yaml_print_escaped("long_name",   rv_instruction.long_name);
    printf("description: |\n  %s\n",  rv_instruction.description);

    yaml_print_escaped("definedBy",   rv_instruction.definedBy);
    yaml_print_escaped("assembly",    rv_instruction.assembly);

    printf("encoding:\n  match: %s\n  variables:\n", rv_instruction.match);
    
    // Parse variables string and emit as YAML
    char *var_str = strdup(rv_instruction.variables);
    char *token = strtok(var_str, ";");
    while (token != NULL) {
        char *colon = strchr(token, ':');
        if (colon) {
            *colon = '\0';
            char *name = token;
            char *location = colon + 1;
            printf("    - name: %s\n", name);
            printf("      location: %s\n", location);
        }
        token = strtok(NULL, ";");
    }
    free(var_str);
    
    printf("access:\n");
    printf("  s: %s\n  u: %s\n  vs: %s\n  vu: %s\n",
           rv_instruction.access_s, rv_instruction.access_u,
           rv_instruction.access_vs, rv_instruction.access_vu);

    yaml_print_escaped("data_independent_timing",
                       rv_instruction.data_independent_timing);

    yaml_print_escaped("operation()", rv_instruction.operation);
}

int main() {
    emit_yaml();
    return 0;
} 