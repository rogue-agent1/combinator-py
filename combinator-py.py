#!/usr/bin/env python3
"""Parser combinators library — compose parsers from small pieces."""
import sys

class Result:
    def __init__(self, value, rest, ok=True):
        self.value, self.rest, self.ok = value, rest, ok

def success(v, r): return Result(v, r, True)
def failure(r): return Result(None, r, False)

def char(c):
    def p(s): return success(c, s[1:]) if s and s[0] == c else failure(s)
    return p

def satisfy(pred):
    def p(s): return success(s[0], s[1:]) if s and pred(s[0]) else failure(s)
    return p

def string(t):
    def p(s): return success(t, s[len(t):]) if s.startswith(t) else failure(s)
    return p

def seq(*parsers):
    def p(s):
        results = []; rest = s
        for parser in parsers:
            r = parser(rest)
            if not r.ok: return failure(s)
            results.append(r.value); rest = r.rest
        return success(results, rest)
    return p

def alt(*parsers):
    def p(s):
        for parser in parsers:
            r = parser(s)
            if r.ok: return r
        return failure(s)
    return p

def many(parser):
    def p(s):
        results = []; rest = s
        while True:
            r = parser(rest)
            if not r.ok: break
            results.append(r.value); rest = r.rest
        return success(results, rest)
    return p

def many1(parser):
    def p(s):
        r = many(parser)(s)
        return r if r.ok and r.value else failure(s)
    return p

def map_p(parser, fn):
    def p(s):
        r = parser(s)
        return success(fn(r.value), r.rest) if r.ok else r
    return p

def between(left, content, right):
    return map_p(seq(left, content, right), lambda v: v[1])

digit = satisfy(str.isdigit)
letter = satisfy(str.isalpha)
number = map_p(many1(digit), lambda ds: int(''.join(ds)))
word = map_p(many1(letter), lambda cs: ''.join(cs))

def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        assert number("123abc").value == 123
        assert number("123abc").rest == "abc"
        assert word("hello world").value == "hello"
        r = seq(number, char('+'), number)("3+4")
        assert r.ok and r.value == [3, '+', 4]
        r = alt(number, word)("hello")
        assert r.ok and r.value == "hello"
        r = between(char('('), number, char(')'))("(42)")
        assert r.ok and r.value == 42
        r = many(char('a'))("aaab")
        assert r.ok and r.value == ['a', 'a', 'a'] and r.rest == 'b'
        print("All tests passed!")
    else:
        print("Parser combinators demo:")
        r = seq(number, char('+'), number)("3+4")
        print(f"  '3+4' -> {r.value}")

if __name__ == "__main__":
    main()
