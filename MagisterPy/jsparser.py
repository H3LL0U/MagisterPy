import json
import re
from .magister_errors import *


class JsParser():
    def __init__(self):
        pass

    def rfind_nth_instance(self, string: str, substring, n, start_from=-1):

        if start_from == -1:
            start_from = None

        index = string.rfind(substring, 0, start_from)

        if index != -1 and n > 1:
            return self.rfind_nth_instance(string, substring, n-1, index)
        return index

    def get_authcode_from_js(self, js_content: str):
        # Fix by https://github.com/JannekeBr
        match = re.search(
            r"=\[`authCode`\].{0,200}?function [\w$]+\(\)\{let [\w$]+=\[([\w$,]+)\];"
            r"return\[([`\d,]+)\]\.map\(", js_content, re.S)
        if not match:
            raise AuthcodeError()
        names = match.group(1).split(",")
        code = ""
        for number in re.findall(r"\d+", match.group(2)):
            name = names[int(number)]
            values = set(re.findall(rf"(?<![\w$.]){re.escape(name)}=`([0-9a-f]+)`", js_content))
            if len(values) != 1:
                raise AuthcodeError(f"authCode part {name} is ambiguous")
            code += values.pop()
        return code
