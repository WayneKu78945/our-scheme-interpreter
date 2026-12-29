# read
# 參數：0 個
# 從 input 再讀一個 S-expression。成功回傳那個 S-expression；讀取錯誤時回傳 error-object。

# set!
# 參數：2 個
# 第一個必須是 symbol，而且不 evaluate；第二個要 evaluate。回傳被設定的新值。這個要能出現在任何 level，不像 define 只能 top-level。

#  (string? (create-error-object "bad input"))  一個型別是 error 的 object 應該不該被檢查為string才對 我不知道為什麼可視化會輸出#t

class Evaluator:
    def __init__(self):
        self.global_env = None
        self.verbose = True
        self.read_callback = None
        self.local_names_key = object()
        self.side_effect_output = False
        self.prompt_printed_for_current_expression = False

    def TransformTrueFalse(self, input):    
        if input == True:
            return ('#t','#t')  #  白癡喔 誰前面寫的屎山阿 害我現在要長這樣 要改又會動到架構
        
        elif input == False:
            return ('nil','nil')  #  白癡喔 誰前面寫的屎山阿 害我現在要長這樣 要改又會動到架構
        return "Error: unknown boolean value"

    def ResetEnvironment(self, environment):
        environment.clear()

    def LocalNames(self, user_env):
        return user_env.get(self.local_names_key, set())

    def MakeLocalEnvironment(self, base_env, local_names):
        local_env = base_env.copy()
        inherited = local_env.get(self.local_names_key, set())
        local_env[self.local_names_key] = set(inherited) | set(local_names)
        return local_env

    def SetBinding(self, symbol_name, value, user_env):
        if symbol_name in self.LocalNames(user_env):
            user_env[symbol_name] = value
            return

        if self.global_env is not None:
            self.global_env[symbol_name] = value

        user_env[symbol_name] = value

    def PrepareSideEffectOutput(self):
        if not self.side_effect_output:
            if not self.prompt_printed_for_current_expression:
                Printer().PrintPrompt()
                self.prompt_printed_for_current_expression = True
            self.side_effect_output = True

    def BuildEnvironment(self, environment):
        environment.clear()
        environment.update({
            "+": ("procedure", "+"),
            "-": ("procedure", "-"),
            "*": ("procedure", "*"),
            "/": ("procedure", "/"),
            ">": ("procedure", ">"),
            ">=": ("procedure", ">="),
            "=": ("procedure", "="),
            "<": ("procedure", "<"),
            "<=": ("procedure", "<="),
            "cons": ("procedure", "cons"),
            "car": ("procedure", "car"),
            "cdr": ("procedure", "cdr"),
            "list": ("procedure", "list"),
            "atom?": ("procedure", "atom?"),
            "pair?": ("procedure", "pair?"),
            "list?": ("procedure", "list?"),
            "null?": ("procedure", "null?"),
            "integer?": ("procedure", "integer?"),
            "real?": ("procedure", "real?"),
            "number?": ("procedure", "number?"),
            "string?": ("procedure", "string?"),
            "boolean?": ("procedure", "boolean?"),
            "symbol?": ("procedure", "symbol?"),
            "eqv?": ("procedure", "eqv?"),
            "equal?": ("procedure", "equal?"),
            "string-append": ("procedure", "string-append"),
            "string>?": ("procedure", "string>?"),
            "string<?": ("procedure", "string<?"),
            "string=?": ("procedure", "string=?"),
            "not": ("procedure", "not"),
            "exit": ("procedure", "exit"),
            "verbose": ("procedure", "verbose"),
            "verbose?": ("procedure", "verbose?"),
            "create-error-object": ("procedure", "create-error-object"),
            "error-object?": ("procedure", "error-object?"),
            "write": ("procedure", "write"),
            "display-string": ("procedure", "display-string"),
            "newline": ("procedure", "newline"),
            "symbol->string": ("procedure", "symbol->string"),
            "number->string": ("procedure", "number->string"),
            "eval": ("procedure", "eval"),
            "read": ("procedure", "read")
        })

    def BuildSpecialFormEnvironment(self, environment):
        environment.clear()
        environment.update({  #  輸入 define好像要#<procedure define>? 之後可能要改這個bug
            "define": ("special_form", "define"),
            "if": ("special_form", "if"),
            "cond": ("special_form", "cond"),
            "begin": ("special_form", "begin"),
            "and": ("special_form", "and"),
            "or": ("special_form", "or"),
            "clean-environment": ("special_form", "clean-environment"),
            "exit": ("special_form", "exit"),
            "quote": ("special_form", "quote"),
            "lambda": ("special_form", "lambda"),
            "let": ("special_form", "let"),
            "set!": ("special_form", "set!"),
        })

    def DetermineType(self, input):

        if isinstance(input, bool):  #  python預設True好像可以為int? 所以這個擺最前面
            return 'boolean'
        
        elif input == 'nil' or input == '#t':
            return 'boolean'
        
        elif isinstance(input, int):
            return 'int'
        
        elif isinstance(input, float):
            return 'float'
        
        elif isinstance(input, str):
            return 'string'
        return "Error: unknown type"
    
    def Primitive_Predicate(self, operator, input):
        if operator == "atom?":
            return not (isinstance(input, tuple) and input[0] == "cons")
        
        elif operator == "pair?":
            return isinstance(input, tuple) and input[0] == 'cons'
        
        elif operator == "list?":
            if not isinstance(input, tuple):
                return False
            if input[0] == 'nil':
                return True
            if input[0] != 'cons':
                return False
            # 這裡要檢查是不是 proper list
            current = input
            while True:
                if current[0] == 'nil':
                    return True
                if current[0] != 'cons':
                    return False
                current = current[2]
        
        elif operator == "null?":
            return isinstance(input, tuple) and input[0] == 'nil'
        
        elif operator == "integer?":
            return isinstance(input, tuple) and input[0] == 'int'
        
        elif operator == "real?":
            return (isinstance(input, tuple) and input[0] in ['int', 'float'])
        
        elif operator == "number?":
            return (isinstance(input, tuple) and input[0] in ['int', 'float'])
        
        elif operator == "string?":
            return isinstance(input, tuple) and input[0] == 'string'
        
        elif operator == "boolean?":
            return isinstance(input, tuple) and input[0] in ['#t', 'nil']
        
        elif operator == "symbol?":
            return isinstance(input, tuple) and input[0] == 'symbol'
    
    class SetFormatError(Exception):
        def __init__(self, node):
            self.node = node
            super().__init__(node)

    class IncorrectNumberOfArguments(Exception):
        def __init__(self, operator):
            self.operator = operator
            super().__init__(operator)

    class DivideByZero(Exception):
        def __init__(self, message):
            self.message = message
            super().__init__(message)

    class DefineFormatError(Exception):
        def __init__(self, node):
            self.node = node
            super().__init__(self, node)

    class ArgumentTypeError(Exception):
        def __init__(self, operator, atom):
            self.operator = operator
            self.atom = atom
            super().__init__(operator, atom)

    class LambdaFormatError(Exception):
        def __init__(self, node):
            self.node = node
            super().__init__(node)
    
    class LetFormatError(Exception):
        def __init__(self, node):
            self.node = node
            super().__init__(node)

    class UnboundConditionError(Exception):
        def __init__(self, node):
            self.node = node
            super().__init__(node)

    class UnboundTestConditionError(Exception):
        def __init__(self, node):
            self.node = node
            super().__init__(node)

    def CheckNumberAndConvert(self, atom, operator):
        # 必須是像 ('int', '3') 或 ('float', '1.23') 這種 2-tuple
        if not (isinstance(atom, tuple) and len(atom) == 2):
            raise Evaluator.ArgumentTypeError(operator, atom)

        tag, number = atom

        if tag == 'int':
            try:
                return int(number), False
            except (TypeError, ValueError):
                raise Evaluator.ArgumentTypeError(operator, atom)

        if tag == 'float':
            try:
                return float(number), True
            except (TypeError, ValueError):
                raise Evaluator.ArgumentTypeError(operator, atom)

        raise Evaluator.ArgumentTypeError(operator, atom)
    
    def CheckStringAndConvert(self, atom, operator):
        if not (isinstance(atom, tuple) and atom[0] == 'string'):
            raise Evaluator.ArgumentTypeError(operator, atom)
        return atom[1][1:-1]  # 去掉外層雙引號
    
    def TurnToBoolean(self, value):
        return isinstance(value, tuple) and value[0] == 'nil'
    
    
    def Not(self, parameters):
            return self.TurnToBoolean(parameters[0])
    
    def And(self, arg_exp_list, user_env, operator_env, special_form_environment, is_top_level=False):
        last = ('#t', '#t')  # 全部都為真時，回傳最後一個 evaluated 結果
        for arg_exp in arg_exp_list:
            try:
                last = self.eval_sexp(arg_exp, user_env, operator_env, special_form_environment, is_top_level=False)
            except Evaluator.NoReturnValueError as error:
                if error.possibly_unbound or error.has_error_node:
                    raise
                raise Evaluator.UnboundConditionError(arg_exp)
            if self.IsFalse(last):   # 只有 nil 是 false
                return last
        return last
    
    def Or(self, arg_exp_list, user_env, operator_env, special_form_environment, is_top_level=False):
        last = ('nil', 'nil')  # 全部都 false 時，回傳最後一個 evaluated 結果
        for arg_exp in arg_exp_list:
            try:
                last = self.eval_sexp(arg_exp, user_env, operator_env, special_form_environment, is_top_level=False)
            except Evaluator.NoReturnValueError as error:
                if error.possibly_unbound or error.has_error_node:
                    raise
                raise Evaluator.UnboundConditionError(arg_exp)
            if not self.IsFalse(last):  # 只要不是 nil 就直接回傳
                return last
        return last

    def Apply(self, operator, parameters, user_env= None, operator_env= None, special_form_environment= None):  # 先檢查IncorrectNumberOfArguments，再檢查ArgumentTypeError
        if operator in ['+','-','*','/','>','>=','=','<','<=']:
            if len(parameters) < 2:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            vals = [self.CheckNumberAndConvert(p, operator)[0] for p in parameters]

        elif operator in ['string>?', 'string<?', 'string=?', 'string-append']:
            if len(parameters) < 2:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            vals = [self.CheckStringAndConvert(p, operator) for p in parameters]

        if operator == "+":
            result = vals[0]
            for v in vals[1:]:
                result += v
            return (self.DetermineType(result), str(result))

        elif operator == "-":
            result = vals[0]
            for v in vals[1:]:
                result -= v
            return (self.DetermineType(result), str(result))
    
        elif operator == "*":
            result = 1
            for v in vals:
                result *= v
            return (self.DetermineType(result), str(result))

        elif operator == "/":
            has_float = any(isinstance(p, tuple) and p[0] == 'float' for p in parameters)
            if has_float:
                result = float(vals[0])
                for v in vals[1:]:
                    if v == 0:
                        raise Evaluator.DivideByZero("ERROR (division by zero) : /")
                    result /= v
                return ('float', str(result))
            else:
                result = int(vals[0])
                for v in vals[1:]:
                    if v == 0:
                        raise Evaluator.DivideByZero("ERROR (division by zero) : /")
                    result = int(result / v)  
                return ('int', str(result))
        
        elif operator == '>' or operator == '>=' or operator == '=' or operator == '<' or operator == '<=':
            for i in range(len(vals) - 1):
                if not self.Comparison(operator, vals[i], vals[i + 1]):
                    return self.TransformTrueFalse(False)

            return self.TransformTrueFalse(True)
        
        elif operator == "atom?" or operator == "pair?" or operator == "list?" or operator == "null?" or operator == "integer?" or operator == "real?" or operator == "number?" or operator == "string?" or operator == "boolean?" or operator == "symbol?":  #  好長喔幹
            if len(parameters) != 1:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            return(self.TransformTrueFalse(self.Primitive_Predicate(operator, parameters[0])))
        
        elif operator == "car":
            if len(parameters) != 1:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            pair = parameters[0]
            if not (isinstance(pair, tuple) and pair[0] == 'cons'):
                raise Evaluator.ArgumentTypeError(operator, pair)
            return self.car(pair)

        elif operator == "cdr":
            if len(parameters) != 1:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            pair = parameters[0]
            if not (isinstance(pair, tuple) and pair[0] == 'cons'):
                raise Evaluator.ArgumentTypeError(operator, pair)
            return self.cdr(pair)
        
        elif operator == "cons":  #  這邊可能是錯的 要記得回來看
            if len(parameters) != 2:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            return ('cons', parameters[0], parameters[1])

        elif operator == "list":
            result = ('nil', 'nil')
            for value in reversed(parameters):
                result = ('cons', value, result)
            return result
        
        elif operator == "eqv?":
            if len(parameters) != 2:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            return self.TransformTrueFalse(self.IsEqv(parameters[0], parameters[1]))

        elif operator == "equal?":
            if len(parameters) != 2:
                raise Evaluator.IncorrectNumberOfArguments(operator)

            return self.TransformTrueFalse(self.IsEqual(parameters[0], parameters[1])) 
        
        elif operator == "string-append":
            result = vals[0]
            for s in vals[1:]:
                result = self.StringAppend(result, s)
            return ('string', '"' + result + '"')

        elif operator == "string>?" or operator == "string<?" or operator == "string=?":
            for i in range(len(vals) - 1):
                if not self.StringComparison(operator, vals[i], vals[i + 1]):
                    return self.TransformTrueFalse(False)
            return self.TransformTrueFalse(True)
        
        elif operator == "not":
            if operator == "not":
                if len(parameters) != 1:
                    raise Evaluator.IncorrectNumberOfArguments(operator)
                return self.TransformTrueFalse(self.Not(parameters))
            
        elif operator == "clean-environment":
            if len(parameters) != 0:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            return "clean-environment"
        
        elif operator == "exit":
            if len(parameters) != 0:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            return "exit"
        
        elif operator == "verbose":
            if len(parameters) != 1:
                raise Evaluator.IncorrectNumberOfArguments(operator)

            self.verbose = not self.IsFalse(parameters[0])
            return self.TransformTrueFalse(self.verbose)

        elif operator == "verbose?":
            if len(parameters) != 0:
                raise Evaluator.IncorrectNumberOfArguments(operator)

            return self.TransformTrueFalse(self.verbose)
        
        elif operator == "create-error-object":
            if len(parameters) != 1:
                raise Evaluator.IncorrectNumberOfArguments(operator)

            if not (isinstance(parameters[0], tuple) and parameters[0][0] == 'string'):
                raise Evaluator.ArgumentTypeError(operator, parameters[0])

            return ('error', parameters[0][1])
        
        elif operator == "error-object?":
            if len(parameters) != 1:
                raise Evaluator.IncorrectNumberOfArguments(operator)

            return self.TransformTrueFalse(
                isinstance(parameters[0], tuple) and parameters[0][0] == 'error')
        
        elif operator == "write":
            if len(parameters) != 1:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            
            self.PrepareSideEffectOutput()
            printer = Printer()

            printer.WriteValue(parameters[0])
            return parameters[0]
        
        elif operator == "display-string":
            if len(parameters) != 1:
                raise Evaluator.IncorrectNumberOfArguments(operator)

            value = parameters[0]
            if not (isinstance(value, tuple) and value[0] in ('string', 'error')):
                raise Evaluator.ArgumentTypeError(operator, value)

            self.PrepareSideEffectOutput()
            printer = Printer()
            printer.DisplayStringValue(value)
            return value
        
        elif operator == "newline":
            if len(parameters) != 0:
                raise Evaluator.IncorrectNumberOfArguments(operator)

            self.PrepareSideEffectOutput()
            printer = Printer()
            printer.PrintNewline()
            return ('nil', 'nil')
        
        elif operator == "symbol->string":
            if len(parameters) != 1:
                raise Evaluator.IncorrectNumberOfArguments(operator)

            value = parameters[0]
            if not (isinstance(value, tuple) and value[0] == 'symbol'):
                raise Evaluator.ArgumentTypeError(operator, value)

            return ('string', '"' + value[1] + '"')
        
        elif operator == "number->string":
            if len(parameters) != 1:
                raise Evaluator.IncorrectNumberOfArguments(operator)

            value = parameters[0]
            if not (isinstance(value, tuple) and value[0] in ('int', 'float')):
                raise Evaluator.ArgumentTypeError(operator, value)

            if value[0] == 'int':
                return ('string', '"' + str(int(value[1])) + '"')

            return ('string', '"' + "{:.3f}".format(float(value[1])) + '"')
        
        elif operator == "eval":
            if len(parameters) != 1:
                raise Evaluator.IncorrectNumberOfArguments(operator)

            eval_env = self.global_env if self.global_env is not None else user_env
            result = self.eval_sexp(
                parameters[0],
                eval_env,
                operator_env,
                special_form_environment,
                is_top_level=True
            )

            if isinstance(result, tuple) and result[0] == 'define' and self.verbose:
                self.PrepareSideEffectOutput()
                Printer().PrintToken(result[1] + " defined")
                print()

            return result
        
        elif operator == "read":
            if len(parameters) != 0:
                raise Evaluator.IncorrectNumberOfArguments(operator)

            return self.read_callback()

    def Comparison(self, operator, input1, input2):
        if operator == ">":
            return input1 > input2
        
        elif operator == ">=":
            return input1 >= input2
        
        elif operator == "=":
            return input1 == input2
        
        elif operator == "<":
            return input1 < input2
        
        elif operator == "<=":
            return input1 <= input2
        
    def StringComparison(self, operator, input1, input2):
        if operator == "string>?":
            return input1 > input2
        elif operator == "string<?":
            return input1 < input2
        elif operator == "string=?":
            return input1 == input2

    def StringAppend(self, input1, input2):
        return input1 + input2

# eqv? 比較偏向「是不是同一個原子 / 同一塊記憶體」

# equal? 比較偏向「內容是否結構相等」 

    def is_string_atom(self, input):  # iseqv的string要特別處理 幹 好麻煩
        return isinstance(input, tuple) and len(input) == 2 and input[0] in ('string', 'error')
    
    def error_and_string_atom(self, x):
        return isinstance(x, tuple) and x[0] in ('string', 'error')
    
    def _is_number_atom(self, x):
        return isinstance(x, tuple) and x[0] in ('int', 'float')

    def _number_value(self, x):
        return int(x[1]) if x[0] == 'int' else float(x[1])

    def _atom_equal(self, a, b):
        if self._is_number_atom(a) and self._is_number_atom(b):
            return self._number_value(a) == self._number_value(b)

        if self.error_and_string_atom(a) and self.error_and_string_atom(b):
            return a[1] == b[1]
        return a == b

    def IsEqv(self, input1, input2):
        # pair: 比 identity
        is_pair1 = isinstance(input1, tuple) and len(input1) == 3 and input1[0] == 'cons'
        is_pair2 = isinstance(input2, tuple) and len(input2) == 3 and input2[0] == 'cons'

        if is_pair1 and is_pair2:
            return input1 is input2
        if is_pair1 or is_pair2:
            return False
        
        if self.is_string_atom(input1) and self.is_string_atom(input2):
            # string 的 eqv? 只在兩者是同一個物件時成立
            return input1 is input2

        # atom / nil / #t / symbol / number / string ...
        return self._atom_equal(input1, input2)

    def IsEqual(self, input1, input2):
        # 深度結構比較 (iterative)
        stack = [(input1, input2)]

        while stack:
            a, b = stack.pop()

            a_is_pair = isinstance(a, tuple) and len(a) == 3 and a[0] == 'cons'
            b_is_pair = isinstance(b, tuple) and len(b) == 3 and b[0] == 'cons'

            if a_is_pair and b_is_pair:
                stack.append((a[1], b[1]))  # car
                stack.append((a[2], b[2]))  # cdr
            elif a_is_pair or b_is_pair:
                return False
            else:
                if not self._atom_equal(a, b):
                    return False

        return True

    def car(self, node):
        return node[1]
    
    def cdr(self, node):
        return node[2]
    
    def Begin(self, parameters, user_env, operator_env, special_form_environment, is_top_level=False):
        if len(parameters) < 1:
            raise Evaluator.IncorrectNumberOfArguments("begin")

        result = None
        for i, exp in enumerate(parameters):
            is_last = (i == len(parameters) - 1)
            try:
                result = self.eval_sexp(exp, user_env, operator_env, special_form_environment, is_top_level=False)
            except Evaluator.NoReturnValueError as error:
                if error.possibly_unbound or error.has_error_node:
                    raise
                if is_last:
                    raise
                result = None
        return result

    class NonListError(Exception):
        def __init__(self, node):
            self.node = node
            super().__init__(node)

    def proper_list_to_pylist(self, node, full_node):
        out = []
        while isinstance(node, tuple) and node[0] == 'cons':
            out.append(node[1])
            node = node[2]

        if not (isinstance(node, tuple) and node[0] == 'nil'):
            raise Evaluator.NonListError(full_node)

        return out

    class UnboundSymbolError(Exception):
        def __init__(self, symbol):
            self.symbol = symbol
            super().__init__(symbol)

    class NonFunction(Exception):
        def __init__(self, value):
            self.value = value
            super().__init__(value)

    class NoReturnValueError(Exception):
        def __init__(self, node, possibly_unbound = False, has_error_node = False):  #  as_error_node 這名字可用，但它不是單純「有 node」而已，因為每個 NoReturnValueError 本來就都有 node。它實際意思是「錯誤 node 已經定案」。
             self.node = node
             self.possibly_unbound = possibly_unbound
             self.has_error_node = has_error_node
             super().__init__(node)
             
    class CondFormatError(Exception):  #  記得回來補
        def __init__(self, node):
            self.node = node
            super().__init__(node)

    class ErrorOfLevel(Exception):
        def __init__(self, operator):
            self.operator = operator
            super().__init__(operator)

    class UnboundParameterError(Exception):
        def __init__(self, node):
            self.node = node
            super().__init__(node)

    def CondCondition(self, clauses, user_env, operator_env, special_form_environment, full_exp):
        # clauses = cond 後面的每一個 clause
        if len(clauses) < 1:
            raise Evaluator.CondFormatError(full_exp)

        # Pass 1: 先統一檢查所有 clause 的格式，避免先被 evaluation error 打斷
        parsed_clauses = []
        for clause in clauses:
            if not (isinstance(clause, tuple) and clause[0] == 'cons'):
                raise Evaluator.CondFormatError(full_exp)
            try:
                clause_items = self.proper_list_to_pylist(clause, full_exp)
            except Evaluator.NonListError:
                raise Evaluator.CondFormatError(full_exp)
            if len(clause_items) < 2:
                raise Evaluator.CondFormatError(full_exp)
            parsed_clauses.append(clause_items)

        # Pass 2: 格式都正確後，才進行 cond evaluation
        for i, clause_items in enumerate(parsed_clauses):
            test_exp = clause_items[0]
            body_exps = clause_items[1:]
            is_last = (i == len(parsed_clauses) - 1)

            # else 只有最後一條 clause 的第一個元素才是 keyword
            if (isinstance(test_exp, tuple) and test_exp[0] == 'symbol' and test_exp[1] == 'else'):
                if not is_last:
                    # 非最後 -> 當普通 symbol 去 evaluate（可能 unbound symbol）
                    try:
                        test_val = self.eval_sexp(test_exp, user_env, operator_env, special_form_environment, is_top_level=False)
                    except Evaluator.NoReturnValueError as error:
                        if error.possibly_unbound or error.has_error_node:
                            raise
                        raise Evaluator.UnboundTestConditionError(test_exp)
                    if not self.IsFalse(test_val):
                        return self.Begin(body_exps, user_env, operator_env, special_form_environment, is_top_level=False)
                    continue
                # 最後 -> keyword else，直接命中
                return self.Begin(body_exps, user_env, operator_env, special_form_environment, is_top_level=False)

            # 一般 clause
            try:
                test_val = self.eval_sexp(test_exp, user_env, operator_env, special_form_environment, is_top_level=False)
            except Evaluator.NoReturnValueError as error:
                if error.possibly_unbound or error.has_error_node:
                    raise
                raise Evaluator.UnboundTestConditionError(test_exp)
            if not self.IsFalse(test_val):
                return self.Begin(body_exps, user_env, operator_env, special_form_environment, is_top_level=False)

        # 全部沒命中
        raise Evaluator.NoReturnValueError(full_exp)


    def IsFalse(self, value):
        return isinstance(value, tuple) and value[0] == "nil"

    def IfConditional(self, arg_exp_list, user_env, operator_env, special_form_environment, exp):
        try:
            test_val = self.eval_sexp(arg_exp_list[0], user_env, operator_env, special_form_environment, is_top_level=False)
        except Evaluator.NoReturnValueError as error:
            if error.possibly_unbound or error.has_error_node:
                raise
            raise Evaluator.UnboundTestConditionError(arg_exp_list[0])
        if not self.IsFalse(test_val):
            return self.eval_sexp(arg_exp_list[1], user_env, operator_env, special_form_environment, is_top_level=False)
        elif len(arg_exp_list) == 3:
            return self.eval_sexp(arg_exp_list[2], user_env, operator_env, special_form_environment, is_top_level=False )
        raise Evaluator.NoReturnValueError(exp)
    

    def ApplyUserProcedure(self, proc, arg_exp_list, user_env, operator_env, special_form_environment):
        params = proc["params"]
        body = proc["body"]

        if len(params) != len(arg_exp_list):
            raise Evaluator.IncorrectNumberOfArguments(proc["name"])  #  好像要加expression? 但範例不一樣

        arg_vals = []
        for a in arg_exp_list:
            try:
                arg_vals.append(
                    self.eval_sexp(a, user_env, operator_env, special_form_environment, is_top_level=False)
                )
            except Evaluator.NoReturnValueError as error:
                if error.possibly_unbound or error.has_error_node:
                    raise
                raise Evaluator.UnboundParameterError(a)


        base_env = self.global_env if self.global_env is not None else user_env
        local_env = self.MakeLocalEnvironment(base_env, params)

        for name, value in zip(params, arg_vals):
            local_env[name] = value

        return self.Begin(
            body,
            local_env,
            operator_env,
            special_form_environment,
            is_top_level=False
        )

    def CheckPrimitiveArityBeforeEval(self, operator, arg_count):
        if operator in ['+', '-', '*', '/', '>', '>=', '=', '<', '<=', 'string>?', 'string<?', 'string=?', 'string-append']:
            if arg_count < 2:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            return

        if operator in ["atom?", "pair?", "list?", "null?", "integer?", "real?", "number?", "string?", "boolean?", "symbol?", "car", "cdr", "not"]:
            if arg_count != 1:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            return

        if operator in ["cons", "eqv?", "equal?"]:
            if arg_count != 2:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            return

        if operator in ["clean-environment", "exit"]:
            if arg_count != 0:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            return
        
        if operator == "verbose":
            if arg_count != 1:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            return
        
        if operator == "verbose?":
            if arg_count != 0:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            return
        
        if operator in ["create-error-object", "error-object?"]:
            if arg_count != 1:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            return
        
        if operator == "write":
            if arg_count != 1:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            return
        
        if operator == "newline":
            if arg_count != 0:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            return
        
        if operator in ["display-string", "symbol->string", "number->string"]:
            if arg_count != 1:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            return
        
        if operator == "eval":
            if arg_count != 1:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            return
        
        if operator == "read":
            if arg_count != 0:
                raise Evaluator.IncorrectNumberOfArguments(operator)
            return

    def eval_sexp(self, exp, user_env, operator_env, special_form_environment, is_top_level):
        tag = exp[0]
        if tag in ('int', 'float', 'string', '#t', 'nil', 'error'):
            return exp
        
        if tag == 'symbol':  #  如果是 symbol，就到 env 裡找它對應的值。
            name = exp[1]

            if name in user_env:
                return user_env[name]
            
            if name in operator_env:
                return operator_env[name]
            
            raise Evaluator.UnboundSymbolError(name)

        # list / function call / special form
        op_exp = self.car(exp)
        arg_exp_list = self.proper_list_to_pylist(self.cdr(exp), exp)

        if op_exp[0] == 'symbol' and op_exp[1] in special_form_environment:
            sf_name = op_exp[1]

        # define:
        #   (define <symbol> <sexp>)
        #   (define (<symbol> <param> ...) <body> ...)
            if sf_name == 'define':
                define_args = arg_exp_list

                if len(define_args) < 2:
                    raise Evaluator.DefineFormatError(exp)

                target = define_args[0]

                if target[0] == 'symbol':
                    if len(define_args) != 2:
                        raise Evaluator.DefineFormatError(exp)

                    symbol_name = target[1]
                    if symbol_name in operator_env or symbol_name in special_form_environment:
                        raise Evaluator.DefineFormatError(exp)

                    if not is_top_level:
                        raise Evaluator.ErrorOfLevel("define")

                    #value = self.eval_sexp(define_args[1], user_env, operator_env, special_form_environment, is_top_level=False)
                    try:
                        value = self.eval_sexp(define_args[1], user_env, operator_env, special_form_environment, is_top_level=False)
                    except Evaluator.NoReturnValueError as error:
                        if error.possibly_unbound or error.has_error_node:
                            raise
                        raise Evaluator.NoReturnValueError(define_args[1], has_error_node=True)
                    user_env[symbol_name] = value
                    return ("define", symbol_name)

                if target[0] == 'cons':
                    try:
                        header = self.proper_list_to_pylist(target, exp)
                    except Evaluator.NonListError:
                        raise Evaluator.DefineFormatError(exp)

                    if len(header) < 1:
                        raise Evaluator.DefineFormatError(exp)

                    func_exp = header[0]
                    if not (isinstance(func_exp, tuple) and func_exp[0] == 'symbol'):
                        raise Evaluator.DefineFormatError(exp)

                    func_name = func_exp[1]
                    if func_name in operator_env or func_name in special_form_environment:
                        raise Evaluator.DefineFormatError(exp)

                    param_names = []
                    for param in header[1:]:
                        if not (isinstance(param, tuple) and param[0] == 'symbol'):
                            raise Evaluator.DefineFormatError(exp)
                        param_names.append(param[1])

                    if not is_top_level:
                        raise Evaluator.ErrorOfLevel("define")

                    user_env[func_name] = ("procedure", {
                        "name": func_name,
                        "params": param_names,
                        "body": define_args[1:],
                    })
                    return ("define", func_name)

                raise Evaluator.DefineFormatError(exp)
            
            elif sf_name == 'lambda':
                if len(arg_exp_list) < 2:
                    raise Evaluator.LambdaFormatError(exp)

                param_exp  = arg_exp_list[0]
                body_exps = arg_exp_list[1:]

                try:
                    params = self.proper_list_to_pylist(param_exp, exp)
                except Evaluator.NonListError:
                    raise Evaluator.LambdaFormatError(exp)

                param_names = []
                for p in params:
                    if not (isinstance(p, tuple) and p[0] == 'symbol'):
                        raise Evaluator.LambdaFormatError(exp)
                    param_names.append(p[1])

                return ("procedure", {
                    "name": "lambda",
                    "params": param_names,
                    "body": body_exps,
                })
            
            elif sf_name == 'let':
                if len(arg_exp_list) < 2:
                    raise Evaluator.LetFormatError(exp)

                binding_exp = arg_exp_list[0]
                body_exps = arg_exp_list[1:]

                try:
                    binding_pairs = self.proper_list_to_pylist(binding_exp, exp)
                except Evaluator.NonListError:
                    raise Evaluator.LetFormatError(exp)

                parsed_bindings = []

                # 先完整檢查 let format，不要邊檢查邊 eval
                for pair in binding_pairs:
                    if not (isinstance(pair, tuple) and pair[0] == 'cons'):
                        raise Evaluator.LetFormatError(exp)

                    try:
                        items = self.proper_list_to_pylist(pair, exp)
                    except Evaluator.NonListError:
                        raise Evaluator.LetFormatError(exp)

                    if len(items) != 2:
                        raise Evaluator.LetFormatError(exp)

                    name_exp, value_exp = items

                    if not (isinstance(name_exp, tuple) and name_exp[0] == 'symbol'):
                        raise Evaluator.LetFormatError(exp)

                    name = name_exp[1]

                    if name in operator_env or name in special_form_environment:
                        raise Evaluator.LetFormatError(exp)

                    parsed_bindings.append((name, value_exp))

                # 注意：let 是 parallel binding，不是 let*
                # 所以所有 value 都要用外層 user_env eval
                evaluated_bindings = []
                for name, value_exp in parsed_bindings:
                    try:
                        value = self.eval_sexp(
                            value_exp,
                            user_env,
                            operator_env,
                            special_form_environment,
                            is_top_level=False
                        )
                    except Evaluator.NoReturnValueError as error:
                        if error.possibly_unbound or error.has_error_node:
                            raise
                        raise Evaluator.NoReturnValueError(value_exp, has_error_node=True)
                    evaluated_bindings.append((name, value))

                local_env = self.MakeLocalEnvironment(
                    user_env,
                    [name for name, value in evaluated_bindings]
                )

                for name, value in evaluated_bindings:
                    local_env[name] = value
                return self.Begin(
                    body_exps,
                    local_env,
                    operator_env,
                    special_form_environment,
                    is_top_level=False
                )
            
            elif sf_name == 'set!':
                if len(arg_exp_list) != 2:
                    raise Evaluator.SetFormatError(exp)

                target = arg_exp_list[0]
                value_exp = arg_exp_list[1]

                if not (isinstance(target, tuple) and target[0] == 'symbol'):
                    raise Evaluator.SetFormatError(exp)

                symbol_name = target[1]

                if symbol_name in operator_env or symbol_name in special_form_environment:
                    raise Evaluator.SetFormatError(exp)

                try:
                    value = self.eval_sexp(
                        value_exp,
                        user_env,
                        operator_env,
                        special_form_environment,
                        is_top_level=False
                    )
                except Evaluator.NoReturnValueError as error:
                    if error.possibly_unbound or error.has_error_node:
                        raise
                    raise Evaluator.NoReturnValueError(value_exp, has_error_node=True)

                self.SetBinding(symbol_name, value, user_env)

                return value
            
            if sf_name == 'quote':
                if len(arg_exp_list) != 1:
                    raise Evaluator.IncorrectNumberOfArguments("quote")
                return arg_exp_list[0]
            
            elif sf_name == 'begin':
                try:
                    return self.Begin(arg_exp_list, user_env, operator_env, special_form_environment, is_top_level=False)
                except Evaluator.NoReturnValueError as error:
                    if error.possibly_unbound or error.has_error_node:
                        raise
                    if is_top_level:
                        raise Evaluator.NoReturnValueError(exp)
                    raise

            elif sf_name == 'if':
                if len(arg_exp_list) < 2 or len(arg_exp_list) > 3:
                    raise Evaluator.IncorrectNumberOfArguments("if")
                return self.IfConditional(arg_exp_list, user_env, operator_env, special_form_environment, exp)

            elif sf_name == 'and' or sf_name == 'or':
                operator = sf_name
                if len(arg_exp_list) < 2:
                    raise Evaluator.IncorrectNumberOfArguments(operator)

                if operator == 'and':
                    return self.And(arg_exp_list, user_env, operator_env, special_form_environment, is_top_level=False)
                
                elif operator == 'or':
                    return self.Or(arg_exp_list, user_env, operator_env, special_form_environment, is_top_level=False)

            elif sf_name == 'cond':
                return self.CondCondition(arg_exp_list, user_env, operator_env, special_form_environment, exp)
            
            elif sf_name == 'clean-environment':
                if not is_top_level:
                    raise Evaluator.ErrorOfLevel("clean-environment")
                if len(arg_exp_list) != 0:
                    raise Evaluator.IncorrectNumberOfArguments("clean-environment")
                self.ResetEnvironment(user_env)
                return ('clean-environment', 'clean-environment')
            
            elif sf_name == 'exit':
                if not is_top_level:
                    raise Evaluator.ErrorOfLevel("exit")
                if len(arg_exp_list) != 0:
                    raise Evaluator.IncorrectNumberOfArguments("exit")
                return "exit"
        try:
            op_val = self.eval_sexp(
                op_exp,
                user_env,
                operator_env,
                special_form_environment,
                is_top_level=False
            )
        except Evaluator.NoReturnValueError as error:
            if error.possibly_unbound or error.has_error_node:
                raise
            raise Evaluator.NoReturnValueError(op_exp, possibly_unbound = True)

        if not (isinstance(op_val, tuple) and len(op_val) == 2 and op_val[0] == 'procedure'):
            raise Evaluator.NonFunction(op_val)

        proc = op_val[1]

        if isinstance(proc, str):
            self.CheckPrimitiveArityBeforeEval(proc, len(arg_exp_list))

            arg_vals = []
            for a in arg_exp_list:
                try:
                    arg_vals.append(
                        self.eval_sexp(
                            a,
                            user_env,
                            operator_env,
                            special_form_environment,
                            is_top_level=False
                        )
                    )
                except Evaluator.NoReturnValueError as error:
                    if error.possibly_unbound or error.has_error_node:
                        raise
                    raise Evaluator.UnboundParameterError(a)

            return self.Apply(proc, arg_vals, user_env, operator_env, special_form_environment)

        if isinstance(proc, dict):
            try:
                return self.ApplyUserProcedure(
                    proc,
                    arg_exp_list,
                    user_env,
                    operator_env,
                    special_form_environment
                )
            except Evaluator.NoReturnValueError as error:
                if error.possibly_unbound or error.has_error_node:
                    raise

                if is_top_level:
                    raise Evaluator.NoReturnValueError(exp)
                raise

class Printer:
    def __init__(self):
        pass

    def PrintEmpty(self):
        # print("\n")
        # print("> " , end="")
        return
    
    def PrintSetFormatError(self, node):
        print("ERROR (SET! format) : ", end="")
        self._PrintNode(node, 0, False)

    def PrintCleanEnvironment(self):
        # print("\n")
        # print("> environment cleaned" , end = "")
        print("environment cleaned", end="")

    def PrintNewline(self):
        print()

    def PrintValue(self, value):
        self._PrintNode(value, 0, False)

    def WriteValue(self, value):
        self._PrintNode(value, 0, False)

    def PrintEscapedStringContent(self, s):
        i = 0
        while i < len(s):
            j = i + 1
            next_ch = s[j] if j < len(s) else None

            if s[i] == '\\' and next_ch == '\\':
                print("\\", end="")
                i += 2
                continue
            if s[i] == '\\' and next_ch == 'n':
                print("\n", end="")
                i += 2
                continue
            if s[i] == '\\' and next_ch == 't':
                print("\t", end="")
                i += 2
                continue
            if s[i] == '\\' and next_ch == '"':
                print("\"", end="")
                i += 2
                continue

            print(s[i], end="")
            i += 1

    def DisplayStringValue(self, value):
        s = value[1]
        if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
            s = s[1:-1]
        self.PrintEscapedStringContent(s)

    # def PrintToken(self, token):
    #     print("\n")
    #     print("> " , end="")
    #     i = 0
    #     while i < len(token):  #  還有一些特殊字元要處理 \n \t \" \\  這些東西在token裡面是原封不動的 但是印出來要轉譯
    #         j = i + 1
    #         next_ch = token[j] if j < len(token) else None

    #         if token[i] == '\\' and next_ch == '\\':
    #             print("\\", end="")
    #             i += 2
    #             continue
    #         if token[i] == '\\' and next_ch == 'n':
    #             print("\n", end="")
    #             i += 2
    #             continue
    #         if token[i] == '\\' and next_ch == 't':
    #             print("\t", end="")
    #             i += 2
    #             continue
    #         if token[i] == '\\' and next_ch == '"':
    #             # i += 1
    #             print("\"", end="")
    #             i += 2
    #             continue

    #         print(token[i], end="")
    #         i += 1

    def PrintToken(self, token):
        self.PrintEscapedStringContent(token)

    def PrintPrompt(self):
        print("\n")
        print("> " , end="")

    def PrintError(self, message, line_index, line_column_index, error_type, error_token=""):
        # print("\n")
        # print("> " , end="")
        
        if error_type == "invalid_dot_without_pattern":
            error_char = "."
        elif error_type == "invalid_pattern_grammar":
            error_char = error_token

        if error_type == "invalid_string":
            print(message + " at Line " + str(line_index) + " Column " + str(line_column_index), end="")
        
        elif error_type == "invalid_pattern_grammar":
            if message == "ERROR (no closing quote) : END-OF-LINE encountered":  #  這裡是為了處理(123 這種問題 因為他會被當成invalid_pattern_grammar 但實際上是no closing quote 所以實際是反應內部的錯誤
                print(message + " at Line " + str(line_index) + " Column " + str(line_column_index), end="")
            elif message == "ERROR (unexpected token) : ')' expected when token":
                print(message + " at Line " + str(line_index) + " Column " + str(line_column_index) + " is >>" + error_char + "<<", end="")
            else:  # patternGrammarWrong 內部產生的錯誤訊息（如 unexpected token 不含 "when token"）
                print(message + " at Line " + str(line_index) + " Column " + str(line_column_index) + " is >>" + error_char + "<<", end="")

        else:
            print(message + " at Line " + str(line_index) + " Column " + str(line_column_index) + " is >>" + error_char + "<<", end="")

    def PrintExit(self):
        print("\n")
        print("> ")
        print("Thanks for using OurScheme!")

    def PrintIncorrectAmountOfArguments(self, operator):
        # print("\n")
        # print("> " + "ERROR (incorrect number of arguments) : " + operator, end="")
        print("ERROR (incorrect number of arguments) : " + operator, end="")

    def PrintIncorrectArgumentType(self, operator, atom):
        # print("\n")
        # print("> ERROR (" + operator + " with incorrect argument type) : ", end="")
        print("ERROR (" + operator + " with incorrect argument type) : ", end="")

        if isinstance(atom, tuple):
            self._PrintNode(atom, 0, False)   # int/float/string/symbol/#t/nil/cons 但沒意外不會有int跟float
        else:
            print(str(atom), end="")

    def PrintEvalError(self, message):
        # print("\n")
        # print("> " + message, end="")
        print(message, end="")


    def PrintNonFunctionError(self, value):
        # print("\n")
        # print("> ERROR (attempt to apply non-function) : ", end="")
        print("ERROR (attempt to apply non-function) : ", end="")

        if isinstance(value, tuple) and value[0] in ("int", "float", "string", "error", "symbol", "#t", "nil"):
            if value[0] == "int":
                print(str(int(value[1])), end="")
            elif value[0] == "float":
                print("{:.3f}".format(float(value[1])), end="")
            elif value[0] in ("string", "error", "symbol"):
                print(value[1], end="")
            else:  # #t / nil
                print(value[0], end="")
        elif isinstance(value, tuple) and value[0] in ("cons", "nil"):
            self._PrintNode(value, 0, False)
        else:
            print(str(value), end="")

    def PrintNonListError(self, node):
        # print("\n")
        # print("> ERROR (non-list) : ", end="")
        print("ERROR (non-list) : ", end="")
        self._PrintNode(node, 0, False)

    def PrintDivideByZeroError(self, message):
        # print("\n")
        # print("> " + message, end="")
        print(message, end="")

    def PrintNoReturnValueError(self, node):
        # print("\n")
        # print("> ERROR (no return value) : ", end="")
        print("ERROR (no return value) : ", end="")
        self._PrintNode(node, 0, False)

    def PrintCondFormatError(self, node):
        # print("\n")
        # print("> ERROR (COND format) : ", end="")
        print("ERROR (COND format) : ", end="")
        self._PrintNode(node, 0, False)

    def PrintDefineFormatError(self, node):
        # print("\n")
        # print("> ERROR (DEFINE format) : ", end="")
        print("ERROR (DEFINE format) : ", end="")
        self._PrintNode(node, 0, False)

    def PrintLambdaFormatError(self, node):
        # print("\n")
        # print("> ERROR (LAMBDA format) : ", end="")
        print("ERROR (LAMBDA format) : ", end="")
        self._PrintNode(node, 0, False)
    
    def PrintLetFormatError(self, node):
        # print("\n")
        # print("> ERROR (LET format) : ", end="")
        print("ERROR (LET format) : ", end="")
        self._PrintNode(node, 0, False)

    def PrintUnboundParameterError(self, node):
        # print("\n")
        # print("> ERROR (unbound parameter) : ", end="")
        print("ERROR (unbound parameter) : ", end="")
        self._PrintNode(node, 0, False)

    def PrintUnboundConditionError(self, node):
        # print("\n")
        # print("> ERROR (unbound condition) : ", end="")
        print("ERROR (unbound condition) : ", end="")
        self._PrintNode(node, 0, False)

    def PrintUnboundTestConditionError(self, node):
        # print("\n")
        # print("> ERROR (unbound test-condition) : ", end="")
        print("ERROR (unbound test-condition) : ", end="")
        self._PrintNode(node, 0, False)

    def PrettyPrintTree(self, tree):
        self._PrintNode(tree, 0, False)

    def _PrintNode(self, node, indent, with_indent):
        if node[0] == 'cons':
            _, car, cdr = node
            if with_indent:
                print(' ' * indent, end='')
            print('( ', end='')
            self._PrintNode(car, indent + 2, False)
            self._PrintCdr(cdr, indent + 2)
            print()
            print(' ' * indent + ')', end='')
        elif node[0] == 'nil':
            if with_indent:
                print(' ' * indent, end='')
            print('nil', end='')
        elif node[0] == '#t':
            if with_indent:
                print(' ' * indent, end='')
            print('#t', end='')
        elif node[0] == 'int':
            if with_indent:
                print(' ' * indent, end='')
            print(str(int(node[1])), end='')
        elif node[0] == 'float':
            if with_indent:
                print(' ' * indent, end='')
            print("{:.3f}".format(float(node[1])), end='')
        elif node[0] in ('string', 'error'):
            if with_indent:
                print(' ' * indent, end='')
            s = node[1]
            i = 0
            while i < len(s):
                j = i + 1
                next_ch = s[j] if j < len(s) else None
                if s[i] == '\\' and next_ch == '\\':
                    print("\\", end="")
                    i += 2
                    continue
                if s[i] == '\\' and next_ch == 'n':
                    print("\n", end="")
                    i += 2
                    continue
                if s[i] == '\\' and next_ch == 't':
                    print("\t", end="")
                    i += 2
                    continue
                if s[i] == '\\' and next_ch == '"':
                    print("\"", end="")
                    i += 2
                    continue
                print(s[i], end="")
                i += 1
        elif node[0] == 'procedure':
            if with_indent:
                print(' ' * indent, end='')
            #print(f"#<procedure {node[1]}>", end='')

            if isinstance(node[1], dict):
                print(f"#<procedure {node[1]['name']}>", end='')
            else:
                print(f"#<procedure {node[1]}>", end='')

        elif node[0] in ('string', 'error'):
            if with_indent:
                print(' ' * indent, end='')
            self.PrintEscapedStringContent(node[1])

        else:  # symbol
            if with_indent:
                print(' ' * indent, end='')
            print(node[1], end='')

    def _PrintCdr(self, node, indent):
        if node[0] == 'nil':
            return
        elif node[0] == 'cons':
            _, car, cdr = node
            print()
            self._PrintNode(car, indent, True)
            self._PrintCdr(cdr, indent)
        else:
            print()
            print(' ' * indent + '.', end='')
            print()
            self._PrintNode(node, indent, True)

class Interpreter:
    tokens = []
    line_index = 1
    line_column_index = 1
    error_message = ""
    error_token = ""
    error_column = 0
    error_line_index = 1
    pattern_line_index = 0  #  這個是為了處理 pattern grammar 的 error
    temp_space_amount = (0, 0)  # 空tuple 這個是為了處理 error 的 column index 
    list_for_pattern_grammar = []  # 這個是為了處理 pattern grammar 的 error
    output = []

    def ReadForPrimitive(self):
        while True:
            if self.tokens:
                token_type, token = self.tokens.pop(0)
                return self.TokenToSexpOrErrorObject(token_type, token)

            try:
                self.line_index = 1
                self.line_column_index = 1
                line = self.ReadInput()
                stripped_line = line.lstrip()
                should_count_prefix_line = (stripped_line == "") or (
                    stripped_line.startswith(';') and len(stripped_line) != len(line)
                )
                self.AllTokensUntilEndOfLine(line)
            except EOFError:
                return self.MakeErrorObject(
                    "ERROR : END-OF-FILE encountered when there should be more input"
                )

            if self.tokens:
                continue

            if should_count_prefix_line:
                self.line_index += 1
            else:
                self.line_index = 1
            self.ResetState()
            self.ResetLineColumnIndex()

    def FormatTokenErrorMessage(self, message, line_index, line_column_index, error_type, error_token=""):
        error_char = ""
        if error_type == "invalid_dot_without_pattern":
            error_char = "."
        elif error_type == "invalid_pattern_grammar":
            error_char = error_token

        if error_type == "invalid_string":
            return message + " at Line " + str(line_index) + " Column " + str(line_column_index)
        
        if error_type == "invalid_pattern_grammar":
            if message == "ERROR (no closing quote) : END-OF-LINE encountered":
                return message + " at Line " + str(line_index) + " Column " + str(line_column_index)
            return message + " at Line " + str(line_index) + " Column " + str(line_column_index) + " is >>" + error_char + "<<"

        return message + " at Line " + str(line_index) + " Column " + str(line_column_index) + " is >>" + error_char + "<<"

    def TokenToSexpOrErrorObject(self, token_type, token):
        if token_type == "tokenize_error":
            return self.MakeErrorObject(
                self.FormatTokenErrorMessage(
                    token["message"],
                    token["line_index"],
                    token["line_column_index"],
                    token["error_type"],
                    token["error_token"],
                )
            )

        if token_type == "invalid_string":
            return self.MakeErrorObject(
                self.FormatTokenErrorMessage(
                    self.error_message,
                    self.line_index,
                    self.line_column_index,
                    token_type,
                )
            )

        if token_type == "(exit)":
            return ('cons', ('symbol', 'exit'), ('nil', 'nil'))

        sexp = self.TokenToSexp(token_type, token)
        if sexp is not None:
            return sexp

        return self.MakeErrorObject(
            self.FormatTokenErrorMessage(
                "ERROR (unexpected token) : atom or '(' expected when token",
                self.line_index,
                self.line_column_index,
                "invalid_pattern_grammar",
                str(token),
            )
        )

    def TokenToSexp(self, token_type, token):
        if token_type == "tree":
            return token
        if token_type == "int":
            return ("int", self.TurnFormat(token))
        if token_type == "float":
            return ("float", self.TurnFormat(token))
        if token_type == "string":
            return ("string", token)
        if token_type == "#t":
            return ("#t", "#t")
        if token_type == "nil":
            return ("nil", "nil")
        if token_type == "symbol":
            return ("symbol", token)
        
    def MakeErrorObject(self, message):
        message = message.replace("\\", "\\\\").replace('"', '\\"')
        return ("error", '"' + message + '"')

    class TokenizeSyntaxError(Exception):
        def __init__(self, message, error_type, line_index, line_column_index, error_token=""):
            self.message = message
            self.error_type = error_type
            self.line_index = line_index
            self.line_column_index = line_column_index
            self.error_token = error_token
            super().__init__(message)

    def EnqueueTokenizeError(self, message, error_type, line_index, line_column_index, error_token=""):
        self.tokens.append(("tokenize_error", {
            "message": message,
            "error_type": error_type,
            "line_index": line_index,
            "line_column_index": line_column_index,
            "error_token": error_token,
        }))

    def __init__(self):
        print("Welcome to OurScheme!",  end="")
        temp = input()  #  我不知道為什麼要忽略第一個input spec好像也沒有寫 但先這樣

    def IsComment(self, s):
        if s.startswith(';'):
            return True
        return False
    
    def IsQuote(self, s):
        if s == "'":
            return True
        return False
    
    def IsNil(self, s):
        if s == 'nil' or s == '#f' or s == '()' :  #  or s == '(' or s == ')'這兩個的好像不該被當nil?
            return True
        return False
    
    def IsOnlyFullPattern(self, s):
        if s.startswith('(') and s.endswith(')') and len(s) == 2:
            return True
        
        if len(s) > 2 and s[0] == '(' and s[1] == ')' and s[2].isspace():
            return True
        return False
    
    def IsSpeicalChar(self, s):  #\n \t \" \\  這東西可能也不需要?
        if s in ['\n', '\t', '\"', '\\']:
            return True
        return False
        
    def IsTrue(self, s):
        if s == 't' or s == '#t':
            return True
        return False

    def IsInt(self, s):
        if not s:
            return False
        if s[0] == '-' or s[0] == '+':
            if len(s) == 1:
                return False
            s = s[1:]
        if not s:
            return False
        for c in s:
            if not c.isdigit():
                return False
        return True
    
    def IsLeftParen(self, s):
        if s == '(':
            return True
        return False
    
    def IsRightParen(self, s):
        if s == ')':
            return True
        return False
    
    def IsFloat(self, s):  #  好醜 但我懶得修
        if len(s) == 0:
            return False
        dot_amount = 0
        temp_s = s
        digit_amount = 0
        if s[0] == '-' or s[0] == '+':
            temp_s = s[1:]

        for c in temp_s:
            if c == '.':
                dot_amount += 1
            elif not c.isdigit():
                return False
            else:
                digit_amount += 1

        if dot_amount > 1:
            return False

        elif digit_amount == 0:
            return False

        return True

    def IsEmpty(self, s):
        if s == "":
            return True
        return False
    
    def IsOnlyDot(self, s):  #  我感覺這也不需要
        for ch in s:
            if ch != '.':
                return False
        return True
    
    def DotWithoutPattern(self, s):  #  這個是為了處理 . 這種問題
        if s.startswith('.') and (len(s) == 1 or s[1].isspace()):
            return True
        return False

    def StripCommentOutsideString(self, s):
        in_string = False
        escaped = False
        for i, ch in enumerate(s):
            if escaped:
                escaped = False
                continue

            if ch == '\\':
                escaped = True
                continue

            if ch == '"':
                in_string = not in_string
                continue

            if ch == ';' and not in_string:
                return s[:i]

        return s
    
    def IsString(self, s):  #  欸恭喜 最後一個字如果不是"就不算string 直接起飛 
        double_quote_amount = 0
        escaped = False
        for ch in s:
            if escaped:
                escaped = False
                continue

            if ch == '\\':
                escaped = True
                continue

            if ch == '"':
                double_quote_amount += 1
                if double_quote_amount == 2:
                    return True
        return False
    
    def IsInValidString(self, s):  #  處理 "hello 的問題 no closing quote  123"test 應該要因為"test會印出error 所以碰到"也要停止並把前面塞入token
        s = self.StripCommentOutsideString(s)
        double_quote_amount = 0
        escaped = False
        for ch in s:
            if escaped:
                escaped = False
                continue

            if ch == '\\':
                escaped = True
                continue

            if ch == '"':
                double_quote_amount += 1

        return double_quote_amount == 1
    
    def IsExit(self, s):
        return (len(s) == 6 and s == "(exit)") or (len(s) > 6 and s.startswith("(exit)") and s[6].isspace())
    
    def MightBeInValidPattern(self, s):  #  (123 處理這種問題
        if s.startswith('(') or s.startswith(')') or s.startswith("'"):
            return True
        return False
    
    def PatternGrammarWrong(self):
        """
        Parse S-expression from list_for_pattern_grammar[0].
        Returns True if grammar error, False if valid.
        If valid, appends ("tree", tree_node) to self.tokens.
        Sets self.remaining_line for leftover content after the expression.
        Reads new input lines if the expression spans multiple lines.
        """
        self.pattern_line_index = 0
        # Keep an absolute line index for current pattern parse so error reporting
        # does not depend on external line-index arithmetic.
        self.error_line_index = self.line_index
        self._pg_line = self.list_for_pattern_grammar[0]
        self._pg_pos = 0

        def _read_new_line():
            self._pg_line = input()  # may raise EOFError
            self._pg_pos = 0
            self.pattern_line_index += 1
            self.error_line_index += 1
            self.temp_space_amount = (0, 0)  # 跨行了就重置

        def _skip_ws():
            while True:
                while self._pg_pos < len(self._pg_line) and self._pg_line[self._pg_pos].isspace():
                    self._pg_pos += 1
                if self._pg_pos >= len(self._pg_line):  #　到句尾了就讀下一行
                    _read_new_line()
                    continue
                if self._pg_line[self._pg_pos] == ';':  #  註解就跳過
                    _read_new_line()
                    continue
                break

        def _peek():
            _skip_ws()
            return self._pg_line[self._pg_pos]

        def _next_token():
            _skip_ws()
            self._last_token_col = self._pg_pos + 1
            ch = self._pg_line[self._pg_pos]

            if ch in '()\'':  #  找括號後直接回傳
                self._pg_pos += 1
                return ch

            if ch == '"':  #  只到string直接做處理
                start = self._pg_pos
                self._pg_pos += 1
                while True:
                    if self._pg_pos >= len(self._pg_line):
                        self.error_column = len(self._pg_line) + 1
                        raise SyntaxError("ERROR (no closing quote) : END-OF-LINE encountered")
                    c = self._pg_line[self._pg_pos]
                    if c == '\\' and self._pg_pos + 1 < len(self._pg_line):  #  確保不會被轉譯
                        self._pg_pos += 2
                        continue
                    if c == '"':  #  找到結尾了就回傳
                        self._pg_pos += 1
                        return self._pg_line[start:self._pg_pos]
                    self._pg_pos += 1

                raise SyntaxError("ERROR (no closing quote) : END-OF-LINE encountered")

            # Check standalone dot
            if ch == '.':  #  感覺這有問題
                nxt = self._pg_pos + 1
                if nxt >= len(self._pg_line) or self._pg_line[nxt].isspace() or self._pg_line[nxt] in '();\'"':
                    self._pg_pos += 1
                    return '.'

            # Regular token
            start = self._pg_pos  #一般token 找到空白或是( ) ; ' "就停止
            while self._pg_pos < len(self._pg_line) and not self._pg_line[self._pg_pos].isspace() and self._pg_line[self._pg_pos] not in '();\'"':
                self._pg_pos += 1
            return self._pg_line[start:self._pg_pos]

        def _make_atom(token):
            if token == 'nil' or token == '#f':
                return ('nil', 'nil')
            if token == 't' or token == '#t':
                return ('#t', '#t')
            if self.IsInt(token):
                return ('int', token)
            if self.IsFloat(token):
                return ('float', token)
            if token.startswith('"'):
                return ('string', token)
            return ('symbol', token)

        def _parse_sexp():
            token = _next_token()

            if token == '(':
                try:
                    if _peek() == ')':
                        _next_token()
                        return ('nil', 'nil')
                except EOFError:
                    raise
                return _parse_list()

            elif token == "'":
                inner = _parse_sexp()
                return ('cons', ('symbol', 'quote'), ('cons', inner, ('nil', 'nil')))

            elif token == ')':
                self.error_token = ')'
                self.error_column = self._last_token_col
                raise SyntaxError("ERROR (unexpected token) : atom or '(' expected")

            elif token == '.':
                self.error_token = '.'
                self.error_column = self._last_token_col
                raise SyntaxError("ERROR (unexpected token) : atom or '(' expected")

            else:
                return _make_atom(token)

        def _parse_list():
            items = []
            found_dot = False
            dot_value = None

            while True:
                try:
                    p = _peek()
                except EOFError:
                    raise

                if p == ')':
                    _next_token()
                    if found_dot and dot_value is None:
                        self.error_token = ')'
                        self.error_column = self._last_token_col
                        raise SyntaxError("ERROR (unexpected token) : atom or '(' expected")
                    break

                if p == '.':
                    dot_token = _next_token()
                    if dot_token != '.':
                        # Not a standalone dot, it's something like .2 (float)
                        items.append(_make_atom(dot_token))
                        continue
                    if len(items) == 0:
                        self.error_token = '.'
                        self.error_column = self._last_token_col
                        raise SyntaxError("ERROR (unexpected token) : atom or '(' expected")
                    if found_dot:  #  
                        self.error_token = '.'
                        self.error_column = self._last_token_col
                        raise SyntaxError("ERROR (unexpected token) : ')' expected")
                    found_dot = True
                    dot_value = _parse_sexp()
                    try:
                        np = _peek()
                    except EOFError:
                        raise
                    if np != ')':  #  dot之後只能接一個sexp然後就結束了 不能再接東西了
                        self.error_token = _next_token()
                        self.error_column = self._last_token_col
                        raise SyntaxError("ERROR (unexpected token) : ')' expected")
                    continue

                item = _parse_sexp()
                items.append(item)

            # Build cons chain
            if found_dot and dot_value is not None:
                result = dot_value
            else:
                result = ('nil', 'nil')

            for item in reversed(items):
                result = ('cons', item, result)

            return result

        # Main
        try:
            tree = _parse_sexp()
            self.remaining_line = self._pg_line[self._pg_pos:]
            self.tokens.append(("tree", tree))
            return False
        except SyntaxError as e:
            self.error_message = str(e)
            return True
        except EOFError:
            raise  # 讓 EOF 直接往上拋到 Run() 的 except EOFError
        
    
    def HasOneDoubleQuote(self, s):  #  這裡要處理 123"test 這種問題
        s = self.StripCommentOutsideString(s)
        if s.startswith('"'):
            return False  #  避免是完整字串的問題
        
        amount = 0
        escaped = False
        for ch in s:
            if escaped:
                escaped = False
                continue

            if ch == '\\':
                escaped = True
                continue

            if ch == '"':
                amount += 1

        return amount == 1
    
    def FindFirstQuoteOrSpace(self, line):
        for i in range(len(line)):
            if line[i] == '"' or line[i].isspace():
                return i
        return 0
    
    def TurnFormat(self, s):
        if self.IsTrue(s):
            return '#t'
        if self.IsNil(s):
            return 'nil'
        
        if self.IsInt(s):  #  這一定要在float前面 不然會被float吃掉 3會變成3.0
            return str(int(s))

        if self.IsFloat(s):
            return "{:.3f}".format(float(s))
        return s
    
    def IsSymbol(self, s):  # 這三小 好像是除了上面幾種以外的東西而且合法都算是 symbol
        if self.IsQuote(s) or self.IsNil(s) or self.IsTrue(s) or self.IsInt(s) or self.IsFloat(s) or self.IsLeftParen(s) or self.IsRightParen(s) or self.IsOnlyDot(s):
            return False
        return True

    def DetermineTokenType(self, token):
        if self.IsQuote(token):
            return "quote"
        elif self.IsNil(token):
            return "nil"
        elif self.IsTrue(token):
            return "#t"
        elif self.IsInt(token):
            return "int"
        elif self.IsFloat(token):
            return "float"
        elif self.IsLeftParen(token):
            return "left_paren"
        elif self.IsRightParen(token):
            return "right_paren"
        elif self.IsOnlyDot(token):
            return "dot"
        return "symbol"

    def SkipFrontWhitespace(self, line):
        i = 0
        space_amount = 0
        while True:
            if i >= len(line):
                return 0, ""
            if not line[i].isspace():
                break
            i += 1
            space_amount += 1
            
        return space_amount, line[i:]
    
    def SkipBackWhitespace(self, line):
        i = len(line) - 1
        space_amount = 0
        while True:
            if i < 0:
                return 0, ""
            if not line[i].isspace():
                break
            i -= 1
            space_amount += 1
        return space_amount, line[:i+1]

    def TokenUntilAllStringEnd(self, line):  #\n \t \" \\ 要處理這些幹東西  樓上print好像處理好了
        i = 0
        double_quote_amount = 0
        while True:
            if i >= len(line):
                return line, ""
            
            if double_quote_amount == 2:
                break

            if line[i] == '"' and (i == 0 or line[i-1] != '\\'):
                double_quote_amount += 1

            i += 1
        return line[:i], line[i:]

    def TokenUntilWhitespaceOrDelimiter(self, line):  #  這裡有問題
        i = 0
        while True:
            if i >= len(line):
                return line, ""
            if line[i].isspace() or line[i] == "\"" or line[i] == '(' or line[i] == ')' or line[i] == ';' or line[i] == "'":
                break
            i += 1
        return line[:i], line[i:]

    def AllTokensUntilEndOfLine(self, line):  # 碰到;要直接塞入tokens 碰到string要直接塞入tokens 其他的話就繼續切 
        while True:
            back_white_space, line = self.SkipBackWhitespace(line)  #  白癡喔 誰寫反的拉 但我現在又不敢動它 怕出事
            Front_white_space, line = self.SkipFrontWhitespace(line)
            self.temp_space_amount = (Front_white_space, self.temp_space_amount[1] + back_white_space)

            if self.IsEmpty(line):
                break

            elif self.IsComment(line):
                break

            elif self.IsExit(line):  #  但只限於 (exit)  因為我不想取名取得太醜 像是ExitInThepattern
                self.tokens.append(("(exit)", line))
                break

            elif self.HasOneDoubleQuote(line) and not self.MightBeInValidPattern(line):  #  這裡要處理 123"test 這種問題
                quote_or_pattern_index = self.FindFirstQuoteOrSpace(line)
                token, line = line[:quote_or_pattern_index], line[quote_or_pattern_index:]
                self.temp_space_amount = (0 , self.temp_space_amount[1])  #  我不知道為什麼測資回報需要重製 spec沒有寫相關的規則 但算了
                if not self.IsEmpty(token):
                    self.tokens.append((self.DetermineTokenType(token), token))

            elif self.IsInValidString(line) and not self.MightBeInValidPattern(line):  #  一樣先處理("test 避免跟下面MightBeInValidpattern搶
                self.line_column_index += len(line) + self.temp_space_amount[0] + self.temp_space_amount[1]
                self.error_message = "ERROR (no closing quote) : END-OF-LINE encountered"
                self.tokens.append(("invalid_string", line))
                break

            elif self.DotWithoutPattern(line) :  #  這裡要先處理 . 避免跟下面MightBeInValidpattern搶 但這邊應該這樣寫嗎?
                self.line_column_index += Front_white_space
                self.error_message = "ERROR (unexpected token) : atom or '(' expected when token"
                self.EnqueueTokenizeError(
                    self.error_message,
                    "invalid_dot_without_pattern",
                    self.line_index,
                    self.line_column_index,
                )
                break

            #  處理(1 2 3) or '123 or )
            elif self.MightBeInValidPattern(line):
                self.list_for_pattern_grammar = [line]

                if self.PatternGrammarWrong():
                    if "unexpected token" in self.error_message:
                        self.error_message = self.error_message + " when token"
                    error_column = self.error_column + self.temp_space_amount[0]
                    error_line_index = self.error_line_index
                    self.EnqueueTokenizeError(
                        self.error_message,
                        "invalid_pattern_grammar",
                        error_line_index,
                        error_column,
                        self.error_token,
                    )
                    break
                else:
                    line = self.remaining_line  # 繼續處理剩餘內容

            elif line.startswith('"') and self.IsString(line):
                token, line = self.TokenUntilAllStringEnd(line)
                self.tokens.append(("string", token))

            else:
                token, line = self.TokenUntilWhitespaceOrDelimiter(line)
                self.tokens.append((self.DetermineTokenType(token), token))

    
    def ReadInput(self):
        return input()

    def ResetState(self):
        self.error_message = ""
        self.error_token = ""
        self.error_column = 0
        self.error_line_index = 1
        self.temp_space_amount = (0, 0)
        self.list_for_pattern_grammar = []

    def ResetLineColumnIndex(self):
        # 若同一行後面還有下一個 input 的有效字元（tokens 非空），這行算下一 input 的第一行 → 1
        # 若同一行後面只剩 space/tab/comment（tokens 已空），這行不算 → 0，等下次 ReadInput +1 變 1
        self.line_column_index = 1
        self.error_column = 0
        self.temp_space_amount = (0, 0)

    def ResetLineIndex(self):
        self.line_index = 1 if self.tokens else 0

    def Run(self):  #  超大數會出事 但spec好像沒寫 可能不用鳥?
        printer = Printer()
        evaluator = Evaluator()
        user_environment = {}
        evaluator.global_env = user_environment
        evaluator.read_callback = self.ReadForPrimitive
        special_form_environment = {}
        operator_environment = {}
        evaluator.BuildEnvironment(operator_environment)
        evaluator.ResetEnvironment(user_environment)
        evaluator.BuildSpecialFormEnvironment(special_form_environment)
        is_top_level = True
        self.line_index = 1

        def PrintPromptIfNeeded():
            if not evaluator.prompt_printed_for_current_expression:
                printer.PrintPrompt()
                evaluator.prompt_printed_for_current_expression = True

        while(True):
            try:
                self.line_column_index = 1
                line = self.ReadInput()
                stripped_line = line.lstrip()
                should_count_prefix_line = (stripped_line == "") or (
                    stripped_line.startswith(';') and len(stripped_line) != len(line)
                )
                self.AllTokensUntilEndOfLine(line)

                if not self.tokens:
                    if should_count_prefix_line:
                        self.line_index += 1
                    else:
                        self.line_index = 1
                    self.ResetState()
                    self.ResetLineColumnIndex()
                    continue

                while self.tokens:
                    token_type, token = self.tokens.pop(0)
                    if token_type == "(exit)":
                        printer.PrintExit()
                        return

                    elif token_type == "tokenize_error":
                        printer.PrintPrompt()
                        printer.PrintError(
                            token["message"],
                            token["line_index"],
                            token["line_column_index"],
                            token["error_type"],
                            token["error_token"],
                        )
                        self.ResetLineIndex()
                        continue

                    elif token_type == "invalid_string":
                        printer.PrintPrompt()
                        printer.PrintError(self.error_message, self.line_index, self.line_column_index, token_type)
                        self.ResetLineIndex()
                        continue

                    elif (token_type == "comment" or token_type == ""):
                        continue

                    elif token_type == "tree":
                        if token == ('cons', ('symbol', 'exit'), ('nil', 'nil')):  #欸幹 我還真的沒想到能這樣搞 他是連著三行 (
                            printer.PrintExit()  # exit
                            return               # )

                        self.ResetLineIndex()  #  我後來才發現的覺得怪怪的 但這個因為印正確的資料 所以不會碰到line跟column的問題
                        evaluator.side_effect_output = False
                        evaluator.prompt_printed_for_current_expression = False
                        try:
                            result = evaluator.eval_sexp(token, user_environment, operator_environment, special_form_environment, is_top_level)

                        except Evaluator.UnboundSymbolError as error:
                            PrintPromptIfNeeded()
                            printer.PrintEvalError("ERROR (unbound symbol) : " + error.symbol)
                            continue
                        except Evaluator.NonListError as error:
                            PrintPromptIfNeeded()
                            printer.PrintNonListError(error.node)  
                            continue
                        except Evaluator.DivideByZero as error:
                            PrintPromptIfNeeded()
                            printer.PrintDivideByZeroError(error.message)
                            continue
                        except Evaluator.IncorrectNumberOfArguments as error:
                            PrintPromptIfNeeded()
                            printer.PrintIncorrectAmountOfArguments(error.operator)
                            continue
                        except Evaluator.NonFunction as error:
                            PrintPromptIfNeeded()
                            printer.PrintNonFunctionError(error.value)
                            continue
                        except Evaluator.ArgumentTypeError as error:
                            PrintPromptIfNeeded()
                            printer.PrintIncorrectArgumentType(error.operator, error.atom)
                            continue
                        except Evaluator.NoReturnValueError as error:
                            PrintPromptIfNeeded()
                            printer.PrintNoReturnValueError(error.node)
                            continue
                        except Evaluator.CondFormatError as error:
                            PrintPromptIfNeeded()
                            printer.PrintCondFormatError(error.node)
                            continue

                        except Evaluator.DefineFormatError as error:
                            PrintPromptIfNeeded()
                            printer.PrintDefineFormatError(error.node)
                            continue

                        except Evaluator.LambdaFormatError as error:
                            PrintPromptIfNeeded()
                            printer.PrintLambdaFormatError(error.node)
                            continue

                        except Evaluator.LetFormatError as error:
                            PrintPromptIfNeeded()
                            printer.PrintLetFormatError(error.node)
                            continue

                        except Evaluator.UnboundParameterError as error:
                            PrintPromptIfNeeded()
                            printer.PrintUnboundParameterError(error.node)
                            continue

                        except Evaluator.UnboundConditionError as error:
                            PrintPromptIfNeeded()
                            printer.PrintUnboundConditionError(error.node)
                            continue

                        except Evaluator.UnboundTestConditionError as error:
                            PrintPromptIfNeeded()
                            printer.PrintUnboundTestConditionError(error.node)
                            continue

                        except Evaluator.SetFormatError as error:
                            PrintPromptIfNeeded()
                            printer.PrintSetFormatError(error.node)
                            continue

                        except Evaluator.ErrorOfLevel as error:
                            PrintPromptIfNeeded()
                            if error.operator == "clean-environment":
                                printer.PrintEvalError("ERROR (level of CLEAN-ENVIRONMENT)")

                            elif error.operator == "exit":
                                printer.PrintEvalError("ERROR (level of EXIT)")

                            elif error.operator == "define":
                                printer.PrintEvalError("ERROR (level of DEFINE)")

                            continue

                        if isinstance(result, tuple) and result[0] in ('cons', 'nil'):
                            PrintPromptIfNeeded()
                            printer.PrettyPrintTree(result)
                            continue  # 印完就不要再走下面的 debug 輸出了

                        # 其他原子值就印一般 token
                        if result[0] == 'int':
                            PrintPromptIfNeeded()
                            printer.PrintToken(str(int(result[1])))

                        elif result[0] == 'float':
                            PrintPromptIfNeeded()
                            printer.PrintToken("{:.3f}".format(float(result[1])))

                        elif result[0] in ('#t', 'nil'):
                            PrintPromptIfNeeded()
                            printer.PrintToken(result[0])

                        elif result[0] in ('string', 'error', 'symbol'):
                            PrintPromptIfNeeded()
                            printer.PrintToken(result[1])

                        elif result[0] == 'define':
                            if evaluator.side_effect_output:
                                printer.PrintEmpty()
                            elif evaluator.verbose:
                                PrintPromptIfNeeded()
                                printer.PrintToken(result[1] + " defined")
                            else:
                                printer.PrintEmpty()

                            continue

                        elif result[0] == 'clean-environment':
                            if evaluator.verbose:
                                PrintPromptIfNeeded()
                                printer.PrintCleanEnvironment()
                            else:
                                printer.PrintEmpty()

                            continue

                        else:
                            PrintPromptIfNeeded()
                            printer.PrettyPrintTree(result)
                        continue    

                    elif (token_type == "#t" or token_type == "nil" or token_type == "float" or token_type == "int"):
                        self.ResetLineIndex()
                        token = self.TurnFormat(token)

                    elif token_type == "symbol":
                        self.ResetLineIndex()
                        try:
                            result = evaluator.eval_sexp(('symbol', token), user_environment, operator_environment, special_form_environment, is_top_level)
                        except Evaluator.UnboundSymbolError as error:
                            printer.PrintPrompt()
                            printer.PrintEvalError("ERROR (unbound symbol) : " + error.symbol)
                            continue

                        if result[0] == 'int':
                            token = str(int(result[1]))
                        elif result[0] == 'float':
                            token = "{:.3f}".format(float(result[1]))
                        elif result[0] == '#t':
                            token = '#t'
                        elif result[0] == 'nil':
                            token = 'nil'
                        elif result[0] == 'string' or result[0] == 'error' or result[0] == 'symbol':
                            token = result[1]


                        else:
                            printer.PrintPrompt()
                            printer.PrettyPrintTree(result)
                            continue

                    elif token_type == "string":
                        self.ResetLineIndex()
                    printer.PrintPrompt()
                    printer.PrintToken(token)
                
                self.ResetState()
                self.ResetLineColumnIndex()
                self.line_index = 1

            except Interpreter.TokenizeSyntaxError as error:
                printer.PrintPrompt()
                printer.PrintError(error.message,error.line_index,error.line_column_index,error.error_type,error.error_token)
                self.tokens.clear()
                self.ResetLineIndex()
                self.ResetState()
                self.ResetLineColumnIndex()
                self.line_index = 1
                continue

            except EOFError:
                print("\n")
                print("> " , end="")
                print("ERROR (no more input) : END-OF-FILE encountered")
                print("Thanks for using OurScheme!")
                break

def main():
    interpreter = Interpreter()
    interpreter.Run()



if __name__ == "__main__":
    main()
