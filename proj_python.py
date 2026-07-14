
import sys
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

class AssemblerError(Exception):   #class el errors ellly hyb3t kolo
    def __init__(self, name: str, pc: int, line_no: int = 0, detail: str = ""):
        super().__init__(name)
        self.name = name
        self.pc = pc
        self.line_no = line_no
        self.detail = detail
        
@dataclass
class Ligne: # el class elly h store feh kol 7aga
    line_no: int
    raw: str
    address: Optional[int] = None
    final_address: Optional[int] = None
    block: str = "DEFAULT"
    label: str = ""
    opcode: str = ""
    operand: str = ""
    object_code: str = ""
class Machine:
    VALID_BLOCKS = {"DEFAULT", "DEFAULTB", "CDATA", "CBLKS"}
    POOL_BLOCK = "POOL"

    DIRECTIVES = {
        "START", "END", "BYTE", "WORD", "RESW", "RESB", "BASE", "NOBASE", "USE",
    }

    REGISTER = {
        "A": 0, "X": 1, "L": 2, "B": 3,
        "S": 4, "T": 5, "F": 6, "PC": 8, "SW": 9,
    }

    def __init__(self): # 5lehom 3la shakl dictionary 
        self.opcode_table = self._default_opcode_table()
        self.lines: List[Ligne] = []
        self.symbol_table: Dict = {}
        self.pool_table: Dict = {}
        self.block_order: List[str] = ["DEFAULT", "DEFAULTB", "CDATA", "CBLKS"]

        self.locctr = {
            "DEFAULT": 0, "DEFAULTB": 0,
            "CDATA": 0, "CBLKS": 0, self.POOL_BLOCK: 0,
        }
        self.block_start = {
            "DEFAULT": 0, "DEFAULTB": 0,
            "CDATA": 0, "CBLKS": 0, self.POOL_BLOCK: 0,
        }


        self.program_name = "" #for the h record
        self.start_address = 0
        self.program_length = 0
        self.first_executable_address = 0 #for the e record
        self.base_value: Optional[int] = None #bey store el base address if pc can't access the address used
        self.modification_records: List[str] = [] #stores the list of modification records

    def _default_opcode_table(self):
        return {
            "ADD":    {"code": 0x18, "formats": [3, 4]},
            "ADDF":   {"code": 0x58, "formats": [3, 4]},
             "ADDR":   {"code": 0x90, "formats": [2]},
            "AND":    {"code": 0x40, "formats": [3, 4]},
            "CLEAR":  {"code": 0xB4, "formats": [2]},
            "COMP":   {"code": 0x28, "formats": [3, 4]},
            "COMPF":  {"code": 0x88, "formats": [3, 4]},
            "COMPR":  {"code": 0xA0, "formats": [2]},
            "DIV":    {"code": 0x24, "formats": [3, 4]},
            "DIVF":   {"code": 0x64, "formats": [3, 4]},
            "DIVR":   {"code": 0x9C, "formats": [2]},
            "FIX":    {"code": 0xC4, "formats": [1]},
            "FLOAT":  {"code": 0xC0, "formats": [1]},
            "HIO":    {"code": 0xF4, "formats": [1]},
             "J":      {"code": 0x3C, "formats": [3, 4]},
            "JEQ":    {"code": 0x30, "formats": [3, 4]},
            "JGT":    {"code": 0x34, "formats": [3, 4]},
            "JLT":    {"code": 0x38, "formats": [3, 4]},
            "JSUB":   {"code": 0x48, "formats": [3, 4]},
            "LDA":    {"code": 0x00, "formats": [3, 4]},
            "LDB":    {"code": 0x68, "formats": [3, 4]},
            "LDCH":   {"code": 0x50, "formats": [3, 4]},
            "LDF":    {"code": 0x70, "formats": [3, 4]},
            "LDL":    {"code": 0x08, "formats": [3, 4]},
            "LDS":    {"code": 0x6C, "formats": [3, 4]},
            "LDT":    {"code": 0x74, "formats": [3, 4]},
             "LDX":    {"code": 0x04, "formats": [3, 4]},
            "LPS":    {"code": 0xD0, "formats": [3, 4]},
            "MUL":    {"code": 0x20, "formats": [3, 4]},
            "MULF":   {"code": 0x60, "formats": [3, 4]},
            "MULR":   {"code": 0x98, "formats": [2]},
            "NORM":   {"code": 0xC8, "formats": [1]},
            "OR":     {"code": 0x44, "formats": [3, 4]},
            "RD":     {"code": 0xD8, "formats": [3, 4]},
            "RMO":    {"code": 0xAC, "formats": [2]},
            "RSUB":   {"code": 0x4C, "formats": [3, 4]},
            "SHIFTL": {"code": 0xA4, "formats": [2]},
            "SHIFTR": {"code": 0xA8, "formats": [2]},
            "SIO":    {"code": 0xF0, "formats": [1]},
            "SSK":    {"code": 0xEC, "formats": [3, 4]},
            "STA":    {"code": 0x0C, "formats": [3, 4]},
            "STB":    {"code": 0x78, "formats": [3, 4]},
            "STCH":   {"code": 0x54, "formats": [3, 4]},
            "STF":    {"code": 0x80, "formats": [3, 4]},
            "STI":    {"code": 0xD4, "formats": [3, 4]},
            "STL":    {"code": 0x14, "formats": [3, 4]},
            "STS":    {"code": 0x7C, "formats": [3, 4]},
            "STSW":   {"code": 0xE8, "formats": [3, 4]},
            "STT":    {"code": 0x84, "formats": [3, 4]},
             "STX":    {"code": 0x10, "formats": [3, 4]},
            "SUB":    {"code": 0x1C, "formats": [3, 4]},
            "SUBF":   {"code": 0x5C, "formats": [3, 4]},
            "SUBR":   {"code": 0x94, "formats": [2]},
            "SVC":    {"code": 0xB0, "formats": [2]},
            "TD":     {"code": 0xE0, "formats": [3, 4]},
            "TIO":    {"code": 0xF8, "formats": [1]},
            "TIX":    {"code": 0x2C, "formats": [3, 4]},
            "TIXR":   {"code": 0xB8, "formats": [2]},
            "WD":     {"code": 0xDC, "formats": [3, 4]},
        }

    def is_inst(self, token: str) -> bool: #to check every token in the line if it is instruction or not 
        if token.startswith("+"):  #checks if it is format 4 or not "containing +"
             return token[1:] in self.opcode_table # if yes so removes the + from format 4 and checks opcode and return t/f
        return token in self.opcode_table #if not so just return t/f

    def is_directive(self, token: str) -> bool: #checks if it is a directive or not and return true or false
        return token in self.DIRECTIVES

    #def starts_with_label(self, token: str) -> bool: #checks on the if the line starts with a command/label (operation) or not "y3ny bade2 b lda 3la tol msln mafesh label zy alpha"
       # return self.is_inst(token) or self.is_directive(token)

    def clean_comment(self, line: str) -> str: #removes comments 
        stripped = line.strip() #removes spaces "strip nfsaha btms7 el spaces elly f awel w a5er el line"
        if not stripped or stripped.startswith("."):  #ems7 el line lw empty line aw awelo .  y3ny comment
            return ""
        if "." in line: #lw feh comment m3 kalam zy elly b3mello dh so
            return line.split(".", 1)[0].strip() #22sem el line seb elly 3la el shemal w strip elly fl ymeen
        return line.strip() #lelse lw normal line just retyrn it "strip hena msh ht8yr 7aga  hya bs btshel spaces fl start w el end lw mafesh so ht keep line as it"


    def parse_number(self, value: str) -> int: #convert string to int
         value = value.strip() #remove spaces
         if value.startswith("0X") or value.startswith("0x"): #check if it is hexa or not "0x10 or 0X10 3lshan keda feh upper"
            return int(value, 16) #lw hexa f3ln 7welha int
         try:
            return int(value)
         except ValueError:
            return int(value, 16) #lw l2 5las return value w 5las

    def byte_length(self, operand: str) -> int: #calculations of size for lc
        if operand.startswith("C'") and operand.endswith("'"): #lw awelha c so kol 1 char =1byte 
             return len(operand[2:-1])
        if operand.startswith("X'") and operand.endswith("'"):#lw awelo x so kol 2 b 1 hexa 3lshan keda 2sm 3la 2     x"abc"
            return len(operand[2:-1]) // 2                                                                           #01234 "means 5od mn 2 elly hya a l7d -1 elly 2bl el a5er elly hwa c "             
        raise AssemblerError("Invalid BYTE constant", 0)  #8er keda edrb error

    def ascii_conv(self, operand: str) -> str: #3lshan a7wel el c'abc' l ascii
        if operand.startswith("C'") and operand.endswith("'"):
            return "".join(f"{ord(c):02X}" for c in operand[2:-1]) #loop over kol char w 7welo ascii ord(char) :02x means w 7welo hexa . join y3ny gm3hom b2a f one word 41+42=4142
        if operand.startswith("X'") and operand.endswith("'"):
             return operand[2:-1]
        raise AssemblerError("Invalid BYTE constant", 0)

    def instruction_format(self, opcode: str) -> int:
        if opcode.startswith("+"): #lw awel inst + means format 4
            return 4
        clean_op = opcode[1:] if opcode.startswith("+") else opcode
        if clean_op in self.opcode_table:
           formats = self.opcode_table[clean_op]["formats"] #else 22ra mn el table aro7 l formats
           return int(formats[0]) #lw [3,4] so format[0] means hat el default =3 l2en lw 4 hykon 2blaha +
        return 3

    def instruction_length(self, line: Ligne) -> int:
        op = line.opcode
        if op in {"START", "END", "BASE", "NOBASE", "USE"}:
            return 0
        if op == "WORD":
            return 3
        if op == "BYTE":
            return self.byte_length(line.operand) #ndh elly fo2 gabha
        if op == "RESW":
            return self.parse_number(line.operand) * 3  #ndh elly fo2 then *3
        if op == "RESB":
            return self.parse_number(line.operand)
        if op.startswith("+"):
             return 4
        if self.is_inst(op):
            
             return self.instruction_format(op)
        raise AssemblerError("Invalid Operation", line.address or 0, line.line_no, f"Unknown opcode: {op}")

    #def final_address(self, block: str, relative_address: int) -> int:
        # return self.block_start[block] + relative_address #3lshan y7seb el address bgd msh bs mkano fl block

   
    def read_file(self, file_name: str) -> None: #open file in read mode w f deh object of file and python will close automatically
        with open(file_name, "r") as f: 
            for line_no, raw_line in enumerate(f, start=1):  #read line by line(raw line dah el text)
                clean = self.clean_comment(raw_line)
                if not clean: #skip lw blank line aw comments 
                    continue

               
                parts = clean.split() #y2sem el token l alpha,lda,#5 3lshan y help fl formats w keda 
                
                label = ""
                opcode = ""
                operand = ""

                if len(parts) == 1:
                  opcode = parts[0]
                

                elif len(parts) == 2:
                 if self.is_inst(parts[0]) or self.is_directive(parts[0]):
                  opcode = parts[0]
                  operand = parts[1]
                 else:
                    label = parts[0]
                    opcode = parts[1]

                elif len(parts) >= 3:
                    label = parts[0]
                    opcode = parts[1]
                    operand = parts[2]

                
                self.lines.append( #ywdy kol 7aga l ligne b2a to store it
                    Ligne(
                        line_no=line_no,
                        raw=clean,
                        label=label,
                        opcode=opcode.upper(),
                        operand=operand.upper(),
                    )
                )

   
    def pass_one(self) -> None:
        current_block = "DEFAULT"
        pool_started = False
        self.block_order = ["DEFAULT", "DEFAULTB", "CDATA", "CBLKS"]
        for block in self.locctr:
          self.locctr[block] = 0

        for line in self.lines:
            op = line.opcode

            if op == "START":
                 if line.operand:
                     self.start_address = self.parse_number(line.operand)
                 else:
                     self.start_address = 0

                 self.program_name = line.label
                 self.locctr[current_block] = self.start_address
                 line.block = current_block
              
                 line.address = self.start_address
                 line.final_address = self.start_address
                 continue

            if op == "USE":
                requested_block = line.operand.strip() or "DEFAULT"
                if requested_block not in self.VALID_BLOCKS:
                    raise AssemblerError(
                        "Unidentified Block Name",
                        self.locctr[current_block],
                        line.line_no,
                        f"unknown block name '{requested_block}'"
                    )
                current_block = requested_block
                line.block = current_block
                line.address = self.locctr[current_block]
                line.final_address = None
                continue

            if op in {"END", "BASE", "NOBASE"}:
                line.block = current_block
                line.address = self.locctr[current_block]
                line.final_address = None
                continue

            line.block = current_block
            line.address = self.locctr[current_block]
            line.final_address = None


            size = self.instruction_length(line)
            
            self.locctr[current_block] += size

            if line.label:
                if line.label in self.symbol_table:
                    raise AssemblerError(
                        "Duplicate Symbol", line.address, line.line_no,
                        f"Symbol '{line.label}' already defined"
                    )
                self.symbol_table[line.label] = {
                  "block": current_block,
                  "relative": line.address,
                  "address": None,
                }
                

            if line.operand and line.operand.startswith("&"):
                if self.POOL_BLOCK not in self.block_order:
                    
                    idx = self.block_order.index("DEFAULTB") + 1
                    self.block_order.insert(idx, self.POOL_BLOCK)
                    self.locctr[self.POOL_BLOCK] = 0
                    self.block_start[self.POOL_BLOCK] = 0
 
                if line.operand not in self.pool_table:
                    pool_value = line.operand[1:] 
                    pool_rel = self.locctr[self.POOL_BLOCK]
                   
    
                    self.pool_table[line.operand] = {
                        "block": self.POOL_BLOCK,
                        "relative": pool_rel,
                        "address": None, 
                        "value": pool_value,
                    }
                    self.locctr[self.POOL_BLOCK] += self.byte_length(pool_value)
 
       
        self.compute_block_layout()
 
       
        self.resolve_addresses()
 
       
        self.program_length = sum(self.locctr[b] for b in self.block_order)
 
        
        end_line = next((l for l in self.lines if l.opcode == "END"), None)
        if end_line and end_line.operand and end_line.operand in self.symbol_table:
            self.first_executable_address = self.symbol_table[end_line.operand]["address"]
        else:
            self.first_executable_address = self.start_address
 
    def compute_block_layout(self) -> None:
       
       current = self.start_address
       for block in self.block_order:
        self.block_start[block] = current
        current += self.locctr[block]
    
      
    def resolve_addresses(self) -> None:
        
        for sym, info in self.symbol_table.items():
            block = info["block"]
            info["address"] = self.block_start[block] + info["relative"]
 
        for key, info in self.pool_table.items():
            block = info["block"]
            info["address"] = self.block_start[block] + info["relative"]
 
       
        for line in self.lines:
            if line.address is not None and line.block in self.block_start:
               
                if line.opcode == "START":
                    line.final_address = line.address
                elif line.opcode in {"USE", "END", "BASE", "NOBASE"}: # These show block-relative, no final needed for object code
                    line.final_address = self.block_start[line.block] + line.address if line.address is not None else None
                else:
                    line.final_address = self.block_start[line.block] + line.address

    
    def write_intermediate(self) -> None:
        with open("intermediate.txt", "w") as f:
            f.write(f"{'Location counter':<16} {'Symbol':<10} {'Instructions':<14} {'Reference'}\n")
            f.write(f"{'-'*16} {'-'*10} {'-'*14} {'-'*10}\n")
            for line in self.lines:
               
                if line.address is None:
                    addr = ""
                else:
                    addr = f"{line.address:04X}"
                f.write(f"{addr:<16} {line.label:<10} {line.opcode:<14} {line.operand}\n")

    def write_symbol_table(self) -> None:
        with open("symbTable.txt", "w") as f:
            f.write(f"{'SYMBOL NAME':<15} {'ADDRESS'}\n")
            for symbol in sorted(self.symbol_table.keys(), key=lambda k: self.symbol_table[k]["address"]):
                info = self.symbol_table[symbol]
                f.write(f"{symbol:<15} {int(info['address']):04X}\n")

    def write_pool_table(self) -> None:
        with open("PoolTable.txt", "w") as f:
            f.write(f"{'POOL NAME':<12} {'ADDRESS':<10} {'LENGTH':<8} {'OBJECT CODE'}\n")
            for operand, info in self.pool_table.items():
                val = info['value']
                try:
                    obj_code = self.ascii_conv(val)
                    length = self.byte_length(val)
                except Exception:
                    obj_code = "?"
                    length = 0
                f.write(f"{operand:<12} {int(info['address']):04X}       {length:<8} {obj_code}\n")

    def write_block_table(self) -> None:
        with open("blockTable.txt", "w") as f:
            f.write(f"{'BLOCK NAME':<12} {'BLOCK NUMBER':<14} {'ADDRESS':<10} {'SIZE'}\n")
            for i, block in enumerate(self.block_order):
                addr = self.block_start.get(block, 0)
                size = self.locctr.get(block, 0)
                f.write(f"{block:<12} {i:<14} {addr:04X}       {size:04X}\n")
            f.write(f"\nTotal program length: {self.program_length:X}\n")

    
    def pass_two(self) -> None:
        for line in self.lines:
            op = line.opcode

            if op in {"START", "END", "RESW", "RESB", "USE", "NOBASE"}:
                line.object_code = ""
                if op == "NOBASE":
                    self.base_value = None
                continue

            if op == "BASE":
                if line.operand not in self.symbol_table:
                    raise AssemblerError("Unidentified Symbols", line.address or 0, line.line_no, f"BASE: {line.operand}")
                self.base_value = int(self.symbol_table[line.operand]["address"])
                line.object_code = ""
                continue

            if op == "BYTE":
                line.object_code = self.ascii_conv(line.operand)
                continue

            if op == "WORD":
                
                if line.operand in self.symbol_table:
                    value = int(self.symbol_table[line.operand]["address"])
                else:
                    value = self.parse_number(line.operand)
                line.object_code = f"{value & 0xFFFFFF:06X}"
                continue

            if self.is_inst(op):
              clean_op = op[1:] if op.startswith("+") else op
              fmt = self.instruction_format(op)

              if fmt == 1:
                 line.object_code = self.generate_format1(clean_op)
              if fmt == 2:
                 line.object_code = self.generate_format2(clean_op, line.operand, line.address, line.line_no)
              if fmt == 3 or fmt==4:
                  line.object_code = self.generate_format34(line, fmt)
            continue
           

            raise AssemblerError("Invalid Operation", line.address or 0, line.line_no, f"Unknown opcode: {op}")

    def generate_format1(self, opcode: str) -> str:
        code = int(self.opcode_table[opcode]["code"])
        return f"{code:02X}"

    def generate_format2(self, opcode: str, operand: str, pc: int, line_no: int) -> str:
        code = int(self.opcode_table[opcode]["code"])
        regs = [r.strip() for r in operand.split(",") if r.strip()]

        if len(regs) == 1:
            r1 = self.REGISTER.get(regs[0], 0)
            r2 = 0
        elif len(regs) == 2:
            r1 = self.REGISTER.get(regs[0])
            r2 = self.REGISTER.get(regs[1])
        else:
            raise AssemblerError("Invalid Register Count", pc, line_no, f"{opcode}: {operand}")

        if r1 is None or r2 is None:
            raise AssemblerError("Unknown Register", pc, line_no, f"Invalid register: {operand}")

        return f"{code:02X}{((r1 << 4) | r2):02X}"

    def generate_format34(self, line: Ligne, fmt: int) -> str:
        raw_opcode = line.opcode[1:] if line.opcode.startswith("+") else line.opcode
        opcode_value = int(self.opcode_table[raw_opcode]["code"])
        operand = line.operand.strip()

        n, i = 1, 1
        x, b, p, e = 0, 0, 0, (1 if fmt == 4 else 0)

        if raw_opcode == "RSUB":
            first_byte = opcode_value | (n << 1) | i
            return f"{first_byte:02X}0000"

        if operand.startswith("#"):
            n, i = 0, 1
            operand = operand[1:]
        elif operand.startswith("@"):
            n, i = 1, 0
            operand = operand[1:]

        if operand.endswith(",X"):
            x = 1
            operand = operand[:-2]

        target_address = 0
        is_immediate_literal = False  
        is_pool_reference = False

        if operand.startswith("&"):
            is_pool_reference = True
            if operand not in self.pool_table:
                raise AssemblerError("Unidentified Symbols", line.address or 0, line.line_no, f"Undefined pooled operand: {operand}")
            target_address = self.pool_table[operand]["address"]
        elif operand in self.symbol_table:
            target_address = self.symbol_table[operand]["address"]
            

        else:
            try:
                if operand.startswith("C'") or operand.startswith("X'"):
                    target_address = int(self.ascii_conv(operand), 16) & 0xFF
                    
                    is_immediate_literal = True
                    n, i = 0, 1
                else:
                    target_address = self.parse_number(operand)
                    is_immediate_literal = True
            except Exception:
                raise AssemblerError("Unidentified Symbols", line.address or 0, line.line_no, f"Invalid operand: {operand}")

        if fmt == 4:
            address_field = target_address & 0xFFFFF
            flags = (x << 3) | (b << 2) | (p << 1) | e
            first_byte = opcode_value + (n << 1) + i
            second_byte = (flags << 4) | ((address_field >> 16) & 0xF)
            third_byte = (address_field >> 8) & 0xFF
            fourth_byte = address_field & 0xFF
            return f"{first_byte:02X}{second_byte:02X}{third_byte:02X}{fourth_byte:02X}"

        # Format 3
        if is_immediate_literal:
            displacement = target_address
            if not (0 <= displacement <= 4095):
                raise AssemblerError("Address Out Of Range", line.address or 0, line.line_no, f"Immediate too large: {target_address}")
            b, p = 0, 0
        else:
            next_pc = (line.final_address or 0) + fmt
            displacement = target_address - next_pc
            if -2048 <= displacement <= 2047:
                p, b = 1, 0
                
                displacement &= 0xFFF
            elif self.base_value is not None:
                displacement = target_address - self.base_value
                if 0 <= displacement <= 4095:
                    b, p = 1, 0
                    displacement &= 0xFFF
                else:
                    raise AssemblerError("Address Out Of Range", line.final_address or 0, line.line_no,
                                         f"Target:{target_address:X} cannot be reached by PC or BASE")
            else:
                raise AssemblerError("Address Out Of Range", line.final_address or 0, line.line_no,
                                     f"Target:{target_address:X} PC:{next_pc:X}")
 
        displacement &= 0xFFF
        flags = (x << 3) | (b << 2) | (p << 1) | e
        first_byte = opcode_value | (n << 1) | i
        second_byte = (flags << 4) | ((displacement >> 8) & 0xF)
        third_byte = displacement & 0xFF
        return f"{first_byte:02X}{second_byte:02X}{third_byte:02X}"

    
    def write_out_pass2(self) -> None:
        with open("out_pass2.txt", "w") as f:
            # ll Header > y3ny ll shemal b width 16 and so on
            f.write(f"{'Location counter':<16} {'Block':<8} {'Symbol':<10} {'Instructions':<14} {'Reference':<12} {'Obj. code'}\n")
            f.write(f"{'-'*16} {'-'*8} {'-'*10} {'-'*14} {'-'*12} {'-'*9}\n") #by3mel el 3lama el - to continue el raw
            for line in self.lines:
                if line.address is None:
                    addr = ""
                else:
                    addr = f"{line.address:04X}"
                block = line.block or "" # Block sabha fadya lw mlhash 7aga
                label = line.label or ""# Symbol sabha fadya lw mlhash 7aga
                opcode = line.opcode or "" # Instruction sabha fadya lw mlhash 7aga
                operand = line.operand or "" # Reference sabha fadya lw mlhash 7aga
                obj_code = line.object_code if line.object_code else "No object code" # Obj. code 7taha b no obj lw mlhash
                f.write(f"{addr:<16} {block:<8} {label:<10} {opcode:<14} {operand:<12} {obj_code}\n") #bygahez kolo f one line b same width el header

    def write_htme(self) -> None:
        text_records: List[Tuple[int, List[str], int]] = [] #to save el final list w kol element(address,object codes)
        block_start_addr = None
        current_codes: List[str] = []
        current_length = 0 #y7seb wslt l kam byte fl record  3lshan yo2af

        for line in self.lines:
           
            if line.opcode and line.opcode.startswith("+") and line.address is not None:
                self.modification_records.append(f"M.{line.final_address + 1:06X}.05")

            if line.opcode == "WORD" and line.operand and not line.operand.isdigit():
                if line.address is not None:
                    self.modification_records.append(f"M.{line.final_address:06X}.06")

            if not line.object_code: #skip elly mlhomsh object code w y2fel el record
                if line.opcode in {"BASE", "NOBASE"}:
                      continue
                if current_codes: #lw feh code stored a2felo w a7oto m3 el t record
                    text_records.append((block_start_addr, current_codes[:], current_length))
                    block_start_addr = None #arg3 asfr kolo tany 3lshan abd2 t record tany
                    current_codes = []
                    current_length = 0
                continue

            obj_len = self.instruction_length(line)
            addr = line.final_address or 0 #a7ot el bdaya of t record b awel address

            if block_start_addr is None: #bdayet record gded
                block_start_addr = addr
            elif addr != block_start_addr + current_length:
                    if current_codes:
                     text_records.append((block_start_addr, current_codes, current_length))
                    block_start_addr = addr
                    current_codes = []
                    current_length = 0

            if current_length + obj_len > 30: #el condition yboz w n3mel record gded lw >30 bytes
                text_records.append((block_start_addr, current_codes[:], current_length))
                block_start_addr = addr
                current_codes = []
                current_length = 0

            current_codes.append(line.object_code) #tol ma ana 22l mn 30 bytes
            current_length += obj_len

        if current_codes: #lw feh code stored a2felo w a7oto m3 el t record
            text_records.append((block_start_addr, current_codes[:], current_length))
        pool_records = self._build_pool_t_records()
        with open("HTME.txt", "w") as f:
            prog = (self.program_name + "XXXXXX")[:6] #program name f 6 bytes lw 22l 7ot x
            f.write(f"H.{prog}.{self.start_address:06X}.{self.program_length:06X}\n")

            for start, codes, length in text_records: #ylef 3la elly et2sm fo2
                joined = ".".join(codes) #ylza2 codes f b3d
                f.write(f"T.{start:06X}.{length:02X}.{joined}\n")

            for record in pool_records:
                f.write(f"{record}\n")

            for record in self.modification_records:
                f.write(f"{record}\n")
          

            f.write(f"E.{self.first_executable_address:06X}\n")

    def _build_pool_t_records(self) -> List[str]:
       
        if not self.pool_table:
            return []
 
        # Sort pool entries by address
        entries = sorted(self.pool_table.values(), key=lambda e: e["address"])
 
        records = []
        start_addr = None
        codes = []
        current_length = 0
 
        for entry in entries:
            val = entry["value"]
            try:
                obj_code = self.ascii_conv(val)
                length = self.byte_length(val)
            except Exception:
                continue
 
            addr = entry["address"]
 
            if start_addr is None:
                start_addr = addr
            elif addr != start_addr + current_length:
                # Flush
                joined = ".".join(codes)
                records.append(f"T.{start_addr:06X}.{current_length:02X}.{joined}")
                start_addr = addr
                codes = []
                current_length = 0
 
            if current_length + length > 30:
                joined = ".".join(codes)
                records.append(f"T.{start_addr:06X}.{current_length:02X}.{joined}")
                start_addr = addr
                codes = []
                current_length = 0
 
            codes.append(obj_code)
            current_length += length
 
        if codes:
            joined = ".".join(codes)
            records.append(f"T.{start_addr:06X}.{current_length:02X}.{joined}")
 
        return records
            

    def write_error(self, error: AssemblerError) -> None:
        with open("error.txt", "w") as f:
            f.write(f"Error : {error.name}\n")
            f.write(f"PC    : {error.pc:06X}\n")
            if error.line_no:
                f.write(f"Line  : line {error.line_no}\n")
            if error.detail:
                f.write(f"Detail: {error.detail}\n")
    

    def execute(self, input_file: str) -> None:
        try:
            self.read_file(input_file)
            self.pass_one()
            self.write_intermediate()
            self.write_symbol_table()
            self.write_pool_table()
            self.write_block_table()
            self.pass_two()
            self.write_out_pass2()
            self.write_htme()
        except AssemblerError as error:
            self.write_error(error)
            sys.exit(1)
if __name__ == "__main__":
    assembler = Machine()
    input_file = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\HP - Victus\OneDrive\Desktop\final\in (2).txt"
    assembler.execute(input_file)