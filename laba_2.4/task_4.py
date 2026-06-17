class SimpleJSON:
    
    @staticmethod
    def serialize(obj, indent=0):
        """Превращает Python объект в JSON строку"""
        if isinstance(obj, dict):
            if not obj:
                return "{}"
            result = "{\n"
            items = []
            for key, val in obj.items():
                items.append('  ' * (indent + 1) + f'"{key}": {SimpleJSON.serialize(val, indent + 1)}')
            result += ",\n".join(items)
            result += "\n" + '  ' * indent + "}"
            return result
        
        elif isinstance(obj, list):
            if not obj:
                return "[]"
            result = "[\n"
            items = [SimpleJSON.serialize(item, indent + 1) for item in obj]
            result += ",\n".join('  ' * (indent + 1) + item for item in items)
            result += "\n" + '  ' * indent + "]"
            return result
        
        elif isinstance(obj, str):
            return f'"{obj}"'
        elif isinstance(obj, bool):
            return "true" if obj else "false"
        elif obj is None:
            return "null"
        else:  # int, float
            return str(obj)
    
    @staticmethod
    def deserialize(json_str):
        json_str = json_str.strip()
        pos = 0
        
        def parse():
            nonlocal pos
            while pos < len(json_str) and json_str[pos] in ' \n\t\r':
                pos += 1
            
            if pos >= len(json_str):
                return None
            
            ch = json_str[pos]
            
            if ch == '{':
                return parse_object()
            elif ch == '[':
                return parse_array()
            elif ch == '"':
                return parse_string()
            elif ch == 't' and json_str[pos:pos+4] == 'true':
                pos += 4
                return True
            elif ch == 'f' and json_str[pos:pos+5] == 'false':
                pos += 5
                return False
            elif ch == 'n' and json_str[pos:pos+4] == 'null':
                pos += 4
                return None
            elif ch == '-' or ch.isdigit():
                return parse_number()
            else:
                raise ValueError(f"Ошибка на позиции {pos}: '{ch}'")
        
        def parse_object():
            nonlocal pos
            obj = {}
            pos += 1
            
            while True:
                while pos < len(json_str) and json_str[pos] in ' \n\t\r':
                    pos += 1
                
                if json_str[pos] == '}':
                    pos += 1
                    break
                
                if json_str[pos] != '"':
                    raise ValueError(f"Ожидалась кавычка на позиции {pos}")
                key = parse_string()
                
                while json_str[pos] in ' \n\t\r':
                    pos += 1
                if json_str[pos] != ':':
                    raise ValueError(f"Ожидалось ':' на позиции {pos}")
                pos += 1
                
                value = parse()
                obj[key] = value
                
                while pos < len(json_str) and json_str[pos] in ' \n\t\r':
                    pos += 1
                if json_str[pos] == '}':
                    pos += 1
                    break
                elif json_str[pos] == ',':
                    pos += 1
                    continue
            
            return obj
        
        def parse_array():
            nonlocal pos
            arr = []
            pos += 1
            
            while True:
                while pos < len(json_str) and json_str[pos] in ' \n\t\r':
                    pos += 1
                
                if json_str[pos] == ']':
                    pos += 1
                    break
                
                arr.append(parse())
                
                while pos < len(json_str) and json_str[pos] in ' \n\t\r':
                    pos += 1
                if json_str[pos] == ']':
                    pos += 1
                    break
                elif json_str[pos] == ',':
                    pos += 1
                    continue
            
            return arr
        
        def parse_string():
            nonlocal pos
            pos += 1
            start = pos
            
            while pos < len(json_str) and json_str[pos] != '"':
                pos += 1
            
            result = json_str[start:pos]
            pos += 1
            return result
        
        def parse_number():
            nonlocal pos
            start = pos
            
            if json_str[pos] == '-':
                pos += 1
            
            while pos < len(json_str) and json_str[pos].isdigit():
                pos += 1
            
            if pos < len(json_str) and json_str[pos] == '.':
                pos += 1
                while pos < len(json_str) and json_str[pos].isdigit():
                    pos += 1
            
            num_str = json_str[start:pos]
            return float(num_str) if '.' in num_str else int(num_str)
        
        return parse()
    
    @staticmethod
    def validate(json_str):
        try:
            SimpleJSON.deserialize(json_str)
            print("JSON валиден")
            return True
        except:
            lines = json_str.split('\n')
            msg = str(e)
            if "позиции" in msg:
                pos = int(msg.split("позиции")[1].split(":")[0])
                count = 0
                for i, line in enumerate(lines, 1):
                    if count + len(line) + 1 > pos:
                        print(f"Ошибка в строке {i}: {msg}")
                        break
                    count += len(line) + 1
            else:
                print(f"{msg}")
            return False