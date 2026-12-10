import string

LETTER = '0123456789' + string.ascii_lowercase
def convert_int(num, base):
    if base == 1:
        print("WARNING! ASKING FOR BASE = 1")
        return '1' * num if num != 0 else '0'

    if base > 36: raise ValueError('base must be >= 1 and <= 36')

    num, rest = divmod(num, base)
    rest = [LETTER[rest]]
    while num >= base:
        num, r = divmod(num, base)
        rest.append(LETTER[r])
    rest.reverse()
    return (LETTER[num] if num else '') + ''.join(str(x) for x in rest)
  
def convert_float(num, base, digits=None):
    num = float(num)
    if digits is None: digits = 6

    num = int(round(num * pow(base, digits)))
    num = convert_int(num, base)
    num = '0'*(digits-len(num))+num if len(num)<=digits else num
    num = num[:-digits] + '.' + num[len(num)-digits:]
    if num.startswith('.'): num = '0' + num
    return num

print(convert_float(1289.2893, 16, 53))
print(convert_float(1.1, 2, 60))
print(convert_float(0.1, 2, 60))
