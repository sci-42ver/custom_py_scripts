# https://stackoverflow.com/q/4838994/21294350
import string
LOG=False
# https://docs.python.org/3/library/decimal.html#decimal-objects
DEFAULT_PREC=53

LETTER = '0123456789' + string.ascii_lowercase
def convert_int(num, base, digits=64):
  LOG and print(f"convert int {num} greater than {base**(digits-1)}")
  if base == 1:
    # only 0 is allowed
    print("WARNING! ASKING FOR BASE = 1")
    return '0'

  if base > 36: raise ValueError('base must be >= 1 and <= 36')

  num, rest = divmod(num, base)
  rest = [LETTER[rest]]
  while num >= base:
    num, r = divmod(num, base)
    rest.append(LETTER[r])
  rest.reverse()
  not num and print("ERROR with null num")
  signifigant_bits=(LETTER[num] if num else '') + ''.join(str(x) for x in rest)
  signifigant_bits_len=len(signifigant_bits)
  res=signifigant_bits
  if digits>=signifigant_bits_len:
    res='0'*(digits-signifigant_bits_len)+res
  return res

def convert_float(num, base, digits=None):
  num = float(num) # num may be int.
  if digits is None: digits = DEFAULT_PREC

  # https://docs.python.org/3/builtins/stdtypes.html default to int.
  num = round(num * pow(base, digits))
  num_str = convert_int(num, base, digits)
  num = num_str[:-digits] + '.' + num_str[len(num_str)-digits:]
  if num.startswith('.'): num = '0' + num
  return num

# same as https://www.wolframalpha.com/input?i=RealDigits%5B1289.2893%2C16%2C13%5D
# {{5, 0, 9, 4, 10, 0, 15, 9, 0, 9, 6, 11, 11}, 3}
print(convert_float(1289.2893, 16))
# same as https://docs.python.org/3/library/decimal.html#decimal-objects https://www.wolframalpha.com/input?i=2%5E%5E1.000110011001100110011001100110011001100110011001101000000000 1.100000000000000088817841970012523233890533447265625
print(convert_float(1.1, 2, 55))
# same as https://docs.python.org/3/tutorial/floatingpoint.html#floating-point-arithmetic-issues-and-limitations 0.0001100110011001100110011001100110011001100110011
print(convert_float(0.1, 2, 55))
# Notice here 1.1 doesn't share the same decimal as 0.1 due to approximation.
print(1.1*2**55-2**55-0.1*2**55) # 3.0
