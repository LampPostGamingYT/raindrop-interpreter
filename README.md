# Raindrop Programming Language

A simple interpreted programming language with a unique syntax.

## Installation

No dependencies required - just Python 3.6+.

## Usage

```bash
python raindrop.py <filename.drop>
```

## Language Syntax

### Comments
```
#(comment) - This line gets ignored by the program
```

### Variables
```
var>[varname]>(varvalue) - Creates a variable
%varname% - References a variable
set>[varname]>[varvalue] - Sets a variable to a new value
```

### Logging
```
log>[logtype]>[message]
# logtype can be: info, warning, error
```

### Control Flow
```
exit - Exits the program
jump>[jumpline] - Jumps to a specific line number
if>[condition]>[funcname] - Conditional execution (currently only supports "=")
func>[funcname] - Calls a function (jumps to function label)
:[funcname] - Defines a function label
```

**Note:** Functions in Raindrop work like jump labels - they don't return to the caller. After a function executes, the program continues sequentially from that point.

### Input/Output
```
prompt>[question]>[returnvariable] - Prompts user for input
wait>(seconds) - Waits for specified seconds
```

### Math API
```
math.add>[first]>[second]>[returnvar]
math.sub>[first]>[second]>[returnvar]
math.mul>[first]>[second]>[returnvar]
math.div>[first]>[second]>[returnvar]
```

## Example

See `example.drop` for a complete example program.

