with open('E:\\Campus_connect-main\\myapp\\templates\\faculty\\f_profile.html', 'r', encoding='utf-8') as f:
    content = f.read()
    lines = content.split('\n')
    
    print("=" * 60)
    print("TEMPLATE TAG ANALYSIS")
    print("=" * 60)
    
    if_count = content.count('{% if ')
    endif_count = content.count('{% endif %}')
    else_count = content.count('{% else %}')
    
    print(f"\nIF tags: {if_count}")
    print(f"ELSE tags: {else_count}")
    print(f"ENDIF tags: {endif_count}")
    
    print(f"\nBalance: {'BALANCED' if if_count == endif_count else 'UNBALANCED'}")
    print(f"Missing ENDIF tags: {if_count - endif_count}")
    
    print("\n" + "=" * 60)
    print("LINE-BY-LINE SEARCH:")
    print("=" * 60)
    
    for i, line in enumerate(lines, 1):
        if '{%' in line and 'block' not in line.lower():
            print(f"Line {i:3d}: {line.strip()}")
