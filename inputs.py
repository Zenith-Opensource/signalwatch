from collections.abc import Mapping


def parse(rows, converters, label):
    if isinstance(rows, (str, bytes, bytearray, Mapping)):
        raise TypeError('rows must be a sequence of CSV rows')
    result=[]
    for i,row in enumerate(rows,1):
        try:
            if isinstance(row, (str, bytes, bytearray, Mapping)) or len(row)!=len(converters):
                raise ValueError('wrong number of columns')
            result.append(tuple(fn(value.strip()) for fn,value in zip(converters,row)))
        except TypeError as exc:
            raise ValueError(f'{label}, row {i}: expected text values. Check the column guide above.') from exc
        except ValueError as exc:
            raise ValueError(f'{label}, row {i}: {exc}. Check the column guide above.') from exc
    return result

def whole(value):
    if not isinstance(value, str):
        raise TypeError('expected a string value')
    n=int(value)
    if n<0:
        raise ValueError('expected a non-negative whole number')
    return n

def yesno(value):
    if not isinstance(value, str):
        raise TypeError('expected a string value')
    if value.lower() not in ('yes','no'):
        raise ValueError('enter yes or no')
    return value.lower()=='yes'
