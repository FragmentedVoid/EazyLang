import os
import subprocess
import sys
import re

declared_vars = {}  # track variable types

def translate_line(line):
    global declared_vars
    line = line.strip()
    if not line or line.startswith("#"):
        return ""

    # ASSIGNMENT
    if "=" in line:
        var, value = map(str.strip, line.split("=", 1))

        # literal string
        if value.startswith('"') and value.endswith('"'):
            declared_vars[var] = "char[]"
            return f'char {var}[256] = {value};'

        # double
        if "." in value:
            declared_vars[var] = "double"
            return f'double {var} = {value};'

        # int
        declared_vars[var] = "int"
        return f'int {var} = {value};'

    # STRING CONCAT PRINTING
    if "+" in line and any('"' in p or declared_vars.get(p.strip()) == "char[]" for p in line.split("+")):
        parts = [p.strip() for p in line.split("+")]

        fmt_parts = []
        args = []

        for p in parts:
            # literal
            if p.startswith('"') and p.endswith('"'):
                fmt_parts.append(p[1:-1])  # raw string
            # string variable
            elif declared_vars.get(p) == "char[]":
                fmt_parts.append("%s")
                args.append(p)
            else:
                # numeric expression
                is_float = (
                    "." in p or
                    declared_vars.get(p) == "double" or
                    any(declared_vars.get(tok) == "double"
                        for tok in re.findall(r'\b\w+\b', p))
                )
                fmt_parts.append("%f" if is_float else "%d")
                args.append(p)

        fmt = "".join(fmt_parts)

        # Build string into a safe buffer
        if args:
            arglist = ", ".join(args)
            return (
                f'char _ez_tmp[512];\n'
                f'    snprintf(_ez_tmp, sizeof(_ez_tmp), "{fmt}", {arglist});\n'
                f'    printf("%s\\n", _ez_tmp);'
            )
        else:
            return f'printf("{fmt}\\n");'

    # STRING LITERAL PRINT
    if line.startswith('"') and line.endswith('"'):
        return f'printf({line} "\\n");'

    # NUMERIC EXPRESSION OR VARIABLE
    tokens = re.findall(r'\b\w+\b', line)
    is_double = any(declared_vars.get(t) == "double" for t in tokens)
    has_decimal = "." in line

        # Detect division operator
    has_division = "/" in line

    # If there's division, promote operands to floating point so C does float division
    if has_division:
        # replace integer literals with literal.0 and identifiers with (double)identifier
        def promote_token(m):
            tok = m.group(0)
            # integer literal -> make it floating literal
            if re.fullmatch(r'[+-]?\d+', tok):
                return tok + '.0'
            # leave numeric floats alone
            if re.fullmatch(r'[+-]?\d*\.\d+([eE][+-]?\d+)?', tok):
                return tok
            # identifier -> cast to double (this makes unknown ints also be treated as double)
            return f'(double){tok}'

        promoted = re.sub(r'\b[0-9]+(?:\.[0-9]+(?:[eE][+-]?\d+)?)?|\b\w+\b', promote_token, line)
        return f'printf("%f\\n", {promoted});'


    # normal double expression
    if is_double or has_decimal:
        return f'printf("%f\\n", {line});'

    # print variable
    if line in declared_vars:
        t = declared_vars[line]
        if t == "int":
            return f'printf("%d\\n", {line});'
        elif t == "double":
            return f'printf("%f\\n", {line});'
        elif t == "char[]":
            return f'printf("%s\\n", {line});'

    # fallback
    return f'printf("%d\\n", {line});'


def translate_file(input_path, output_path):
    with open(input_path, 'r') as infile, open(output_path, 'w') as outfile:
        outfile.write('#include <stdio.h>\n\nint main() {\n')
        for line in infile:
            c_line = translate_line(line)
            if c_line:
                outfile.write(f'    {c_line}\n')
        outfile.write('    return 0;\n}\n')

def main():
    if len(sys.argv) != 2:
        print("Usage: python EazyLang.py <filename.ez>")
        return

    ez_file = os.path.join("Programs", sys.argv[1])
    base_name = os.path.splitext(os.path.basename(ez_file))[0]

    # Prepare output directories
    os.makedirs("output", exist_ok=True)
    c_file = os.path.join("output", f"{base_name}.c")
    exe_file = os.path.join("output", f"{base_name}.exe")

    # Translate to C
    translate_file(ez_file, c_file)
    print(f"Translated {ez_file} → {c_file}")

    # Path to MSVC compiler setup script
    vcvars_path = r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"

    # Compile using MSVC
    compile_cmd = f'"{vcvars_path}" && cl "{c_file}" /Fe:"{exe_file}"'

    try:
        print("Compiling...")
        subprocess.run(compile_cmd, shell=True, check=True)
        print("Running program:")
        subprocess.run(f'"{exe_file}"', shell=True)
    except subprocess.CalledProcessError:
        print("Compilation failed!")

if __name__ == "__main__":
    main()

