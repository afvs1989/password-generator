# -*- coding: utf-8 -*-
"""CLI y menú interactivo para pgcli."""
import argparse
from .core import (
    build_charset, generate_password, assess_password, entropy_bits, strength_label
)

def interactive_menu():
    print("=== Generador Seguro de Contraseñas (pgcli) ===")
    while True:
        print("\nElige una opción:")
        print("1) Generar contraseña")
        print("2) Evaluar contraseña existente")
        print("3) Generación en lote")
        print("4) Salir")
        choice = input("> ").strip()
        if choice == "1":
            try:
                length = int(input("Longitud (recomendado ≥ 12): ").strip())
            except ValueError:
                print("Longitud no válida.")
                continue
            use_lower = input("¿Incluir minúsculas? (S/n): ").strip().lower() != "n"
            use_upper = input("¿Incluir mayúsculas? (S/n): ").strip().lower() != "n"
            use_digits = input("¿Incluir dígitos? (S/n): ").strip().lower() != "n"
            use_symbols = input("¿Incluir símbolos? (S/n): ").strip().lower() != "n"
            exclude_amb = input("¿Excluir caracteres ambiguos? (S/n): ").strip().lower() != "n"
            extra = input("Símbolos extra (opcional): ").strip()
            try:
                pw = generate_password(length, use_lower, use_upper, use_digits, use_symbols, exclude_amb, extra)
            except Exception as e:
                print(f"Error: {e}")
                continue
            charset = build_charset(use_lower, use_upper, use_digits, use_symbols, exclude_amb, extra)
            bits = entropy_bits(pw, len(charset))
            print("\nContraseña generada:\n", pw)
            print(f"Entropía aprox.: {bits:.1f} bits")
            print(f"Fortaleza: {strength_label(bits)}")
        elif choice == "2":
            pw = input("Introduce la contraseña a evaluar: ")
            bits, label, warnings = assess_password(pw)
            print(f"Entropía estimada: {bits:.1f} bits - {label}")
            if warnings:
                print("Advertencias:")
                for w in warnings:
                    print(" -", w)
            else:
                print("Sin advertencias detectadas.")
        elif choice == "3":
            try:
                count = int(input("¿Cuántas contraseñas?: ").strip())
                length = int(input("Longitud de cada una: ").strip())
            except ValueError:
                print("Valores no válidos.")
                continue
            use_lower = input("¿Incluir minúsculas? (S/n): ").strip().lower() != "n"
            use_upper = input("¿Incluir mayúsculas? (S/n): ").strip().lower() != "n"
            use_digits = input("¿Incluir dígitos? (S/n): ").strip().lower() != "n"
            use_symbols = input("¿Incluir símbolos? (S/n): ").strip().lower() != "n"
            exclude_amb = input("¿Excluir caracteres ambiguos? (S/n): ").strip().lower() != "n"
            extra = input("Símbolos extra (opcional): ").strip()
            try:
                charset = build_charset(use_lower, use_upper, use_digits, use_symbols, exclude_amb, extra)
                passwords = [generate_password(length, use_lower, use_upper, use_digits, use_symbols, exclude_amb, extra) for _ in range(count)]
            except Exception as e:
                print(f"Error: {e}")
                continue
            save = input("¿Guardar en archivo? (s/N): ").strip().lower() == "s"
            if save:
                fname = input("Nombre de archivo (ej. passwords.txt): ").strip() or "passwords.txt"
                try:
                    with open(fname, "w", encoding="utf-8") as f:
                        for pw in passwords:
                            bits = entropy_bits(pw, len(charset))
                            f.write(f"{pw}\t{bits:.1f} bits\n")
                    print(f"Guardado en: {fname}")
                except Exception as e:
                    print(f"No se pudo guardar el archivo: {e}")
            else:
                for i, pw in enumerate(passwords, 1):
                    bits = entropy_bits(pw, len(charset))
                    print(f"{i:02d}) {pw} \t({bits:.1f} bits)")
        elif choice == "4":
            print("¡Hasta luego!")
            break
        else:
            print("Opción no válida.")

def parse_args():
    parser = argparse.ArgumentParser(description="pgcli - Generador seguro de contraseñas (CLI)")
    parser.add_argument("-l", "--length", type=int, help="Longitud de la contraseña (por defecto 16)", default=16)
    parser.add_argument("--no-lower", action="store_true", help="Excluir minúsculas")
    parser.add_argument("--no-upper", action="store_true", help="Excluir mayúsculas")
    parser.add_argument("--no-digits", action="store_true", help="Excluir dígitos")
    parser.add_argument("--symbols", action="store_true", help="Incluir símbolos")
    parser.add_argument("--extra-symbols", type=str, default="", help="Símbolos extra a incluir")
    parser.add_argument("--include-ambiguous", action="store_true", help="Permitir caracteres ambiguos")
    parser.add_argument("-n", "--count", type=int, default=1, help="Cantidad de contraseñas a generar (modo no interactivo)")
    parser.add_argument("-o", "--output", type=str, help="Archivo de salida (opcional)")
    parser.add_argument("--assess", type=str, help="Evaluar una contraseña dada y salir")
    parser.add_argument("-i", "--interactive", action="store_true", help="Entrar en modo interactivo de menú")
    return parser.parse_args()

def main():
    args = parse_args()
    if args.interactive:
        return interactive_menu()
    if args.assess:
        bits, label, warnings = assess_password(args.assess)
        print(f"Entropía estimada: {bits:.1f} bits - {label}")
        if warnings:
            print("Advertencias:")
            for w in warnings:
                print(" -", w)
        return
    try:
        from .core import build_charset, generate_password, entropy_bits
        pw_list = []
        charset = build_charset(not args.no_lower, not args.no_upper, not args.no_digits, args.symbols, not args.include_ambiguous, args.extra_symbols)
        for _ in range(args.count):
            pw = generate_password(
                length=args.length,
                use_lower=not args.no_lower,
                use_upper=not args.no_upper,
                use_digits=not args.no_digits,
                use_symbols=args.symbols,
                exclude_ambiguous=not args.include_ambiguous,
                extra_symbols=args.extra_symbols
            )
            pw_list.append(pw)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                for pw in pw_list:
                    bits = entropy_bits(pw, len(charset))
                    f.write(f"{pw}\t{bits:.1f} bits\n")
            print(f"Se guardaron {len(pw_list)} contraseñas en {args.output}")
        else:
            for i, pw in enumerate(pw_list, 1):
                bits = entropy_bits(pw, len(charset))
                print(f"{i:02d}) {pw} \t({bits:.1f} bits)")
    except Exception as e:
        import sys
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
