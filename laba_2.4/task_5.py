import re

class SimpleXML:
    
    @staticmethod
    def serialize(obj, root_tag="root"):
        if isinstance(obj, dict):
            return SimpleXML._dict_to_xml(obj, root_tag, 0)
        return f"<{root_tag}>{str(obj)}</{root_tag}>"
    
    @staticmethod
    def _dict_to_xml(obj, tag, indent):
        spaces = "  " * indent
        result = f"{spaces}<{tag}"
        
        attrs = obj.get('@attributes', {}) if isinstance(obj, dict) else {}
        for key, val in attrs.items():
            result += f' {key}="{val}"'
        
        text = obj.get('#text', '') if isinstance(obj, dict) else str(obj) if obj else ''
        children = {k: v for k, v in obj.items() if k not in ['@attributes', '#text']} if isinstance(obj, dict) else {}
        
        if not children and not text:
            result += " />\n"
            return result
        
        result += ">"
        
        if text:
            result += SimpleXML._escape(text)
        
        if children:
            if text:
                result += "\n"
            for name, val in children.items():
                if isinstance(val, list):
                    for item in val:
                        result += SimpleXML._dict_to_xml(item, name, indent + 1)
                else:
                    result += SimpleXML._dict_to_xml(val, name, indent + 1)
            if text:
                result += spaces
        
        result += f"</{tag}>\n"
        return result
    
    @staticmethod
    def deserialize(xml_str):
        xml_str = xml_str.strip()
        parser = SimpleXML._Parser(xml_str)
        return parser.parse()
    
    class _Parser:
        def __init__(self, xml):
            self.xml = xml
            self.pos = 0
            self.line = 1
        
        def parse(self):
            self._skip_whitespace()
            if self.pos >= len(self.xml) or self.xml[self.pos] != '<':
                raise ValueError(f"Expected '<' at line {self.line}")
            
            # Проверяем на закрывающий тег
            if self.pos + 1 < len(self.xml) and self.xml[self.pos + 1] == '/':
                return None, self.pos
            
            tag_name, attrs, self.pos, is_self_closing = self._parse_opening_tag()
            result = {tag_name: {'@attributes': attrs} if attrs else {}}
            
            # Если тег самозакрывающийся, сразу возвращаем результат
            if is_self_closing:
                if not attrs:
                    result[tag_name] = None
                return result, self.pos
            
            content_text = ""
            children = []
            
            while self.pos < len(self.xml):
                self._skip_whitespace()
                
                if self.pos >= len(self.xml):
                    raise ValueError(f"Unclosed tag {tag_name} at line {self.line}")
                
                if self.xml[self.pos] == '<':
                    if self.pos + 1 < len(self.xml) and self.xml[self.pos + 1] == '/':
                        closing_name, self.pos = self._parse_closing_tag()
                        if closing_name != tag_name:
                            raise ValueError(f"Tag mismatch: expected </{tag_name}>, found </{closing_name}> at line {self.line}")
                        break
                    else:
                        child, self.pos = self.parse()
                        if child is not None:
                            children.append(child)
                else:
                    start = self.pos
                    while self.pos < len(self.xml) and self.xml[self.pos] != '<':
                        self.pos += 1
                    content_text = self.xml[start:self.pos].strip()
            
            if children:
                for child in children:
                    for k, v in child.items():
                        if k in result[tag_name]:
                            if not isinstance(result[tag_name][k], list):
                                result[tag_name][k] = [result[tag_name][k]]
                            result[tag_name][k].append(v)
                        else:
                            result[tag_name][k] = v
            elif content_text:
                result[tag_name]['#text'] = content_text
            elif not result[tag_name] and not attrs:
                result[tag_name] = None
            
            return result, self.pos
        
        def _skip_whitespace(self):
            while self.pos < len(self.xml) and self.xml[self.pos] in ' \t\n\r':
                if self.xml[self.pos] == '\n':
                    self.line += 1
                self.pos += 1
        
        def _parse_opening_tag(self):
            if self.xml[self.pos] != '<':
                raise ValueError(f"Expected '<' at line {self.line}")
            
            self.pos += 1
            start = self.pos
            
            while self.pos < len(self.xml) and self.xml[self.pos] not in ' \t\n\r/>':
                self.pos += 1
            
            name = self.xml[start:self.pos]
            if not name:
                raise ValueError(f"Empty tag name at line {self.line}")
            
            attrs = {}
            is_self_closing = False
            self._skip_whitespace()
            
            while self.pos < len(self.xml) and self.xml[self.pos] not in '>':
                if self.xml[self.pos] == '/':
                    self.pos += 1
                    if self.pos < len(self.xml) and self.xml[self.pos] == '>':
                        is_self_closing = True
                        self.pos += 1
                        return name, attrs, self.pos, is_self_closing
                    raise ValueError(f"Invalid character at line {self.line}")
                
                attr_start = self.pos
                while self.pos < len(self.xml) and self.xml[self.pos] not in '= \t\n\r':
                    self.pos += 1
                attr_name = self.xml[attr_start:self.pos]
                
                self._skip_whitespace()
                if self.pos >= len(self.xml) or self.xml[self.pos] != '=':
                    raise ValueError(f"Expected '=' after {attr_name} at line {self.line}")
                
                self.pos += 1
                self._skip_whitespace()
                
                quote = self.xml[self.pos]
                if quote not in '"\'':
                    raise ValueError(f"Expected quotes for {attr_name} at line {self.line}")
                
                self.pos += 1
                val_start = self.pos
                while self.pos < len(self.xml) and self.xml[self.pos] != quote:
                    self.pos += 1
                
                attr_val = self.xml[val_start:self.pos]
                attrs[attr_name] = attr_val
                self.pos += 1
                self._skip_whitespace()
            
            if self.pos >= len(self.xml) or self.xml[self.pos] != '>':
                raise ValueError(f"Expected '>' at line {self.line}")
            
            self.pos += 1
            return name, attrs, self.pos, is_self_closing
        
        def _parse_closing_tag(self):
            if self.xml[self.pos] != '<' or self.xml[self.pos + 1] != '/':
                raise ValueError(f"Expected closing tag at line {self.line}")
            
            self.pos += 2
            start = self.pos
            
            while self.pos < len(self.xml) and self.xml[self.pos] != '>':
                self.pos += 1
            
            name = self.xml[start:self.pos]
            self.pos += 1
            return name, self.pos
    
    @staticmethod
    def validate(xml_str):
        try:
            SimpleXML.deserialize(xml_str)
            return True, None
        except ValueError as e:
            return False, str(e)
    
    @staticmethod
    def _escape(text):
        replacements = {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&apos;'}
        for k, v in replacements.items():
            text = text.replace(k, v)
        return text


if __name__ == "__main__":
    xml_string = '''<iotNetwork id="net-001" location="Factory A">
    <device id="dev-1001" type="temperature_sensor" status="online">
        <firmware version="1.2.3" lastUpdate="2026-04-01T10:00:00Z"/>

        <metrics>
            <entry timestamp="2026-04-05T10:00:00Z">
                <temperature>22.5</temperature>
                <humidity>45.2</humidity>
            </entry>
            <entry timestamp="2026-04-05T10:05:00Z">
                <temperature>22.8</temperature>
                <humidity>44.9</humidity>
            </entry>
        </metrics>

        <alerts>
            <alert type="threshold" severity="warning">
                Temperature approaching limit
            </alert>
        </alerts>
    </device>
</iotNetwork>'''
    
    print("Валидация:")
    is_valid, error = SimpleXML.validate(xml_string)
    print(f"Валиден: {is_valid}")
    if error:
        print(f"Ошибка: {error}")
    
    print("\nДереализация:")
    result = SimpleXML.deserialize(xml_string)
    print(result)
    
    print("\nСериализация")
    serialized = SimpleXML.serialize(result)
    print(serialized)