# PP 3.6 uses scale factors 3 and 7; x86-64 only encodes 1, 2, 4, 8. The assembler must reject these.
    leaq (%rdx,%rbx,3), %rax
    leaq 2(%rbx,%rbx,7), %rax
