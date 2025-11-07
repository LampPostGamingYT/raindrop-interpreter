#!/usr/bin/env python3
"""
Raindrop Programming Language Interpreter
Interprets .drop files according to the Raindrop language specification.
"""

import sys
import re
import time
from typing import Dict, List, Optional, Tuple, Any
try:
    import tkinter as tk
    from tkinter import font as tkfont
    TKINTER_AVAILABLE = True
except ImportError:
    TKINTER_AVAILABLE = False
    print("Warning: tkinter not available. Graphics API will not work.")


class GraphicsManager:
    """Manages graphics rendering using tkinter."""
    
    def __init__(self, interpreter: 'RaindropInterpreter'):
        self.interpreter = interpreter
        self.render_queue: List[Dict[str, Any]] = []
        self.window: Optional[tk.Tk] = None
        self.canvas: Optional[tk.Canvas] = None
        self.text_items: List[int] = []  # Track text items for pen clearing
        self.rendered_objects: List[Any] = []  # Track rendered canvas items
        self.window_size = (800, 600)
        self.pending_function_calls: List[str] = []  # Functions to call from button clicks
        self.button_registry: List[Dict[str, Any]] = []  # Store all button info for click detection
        
    def get_sprite_color(self, sprite_name: str) -> str:
        """Get color for sprite name. Returns hex color."""
        sprite_map = {
            "buttonBlank": "#CCCCCC",  # Light gray
            "buttonYes": "#4CAF50",     # Green
            "buttonNo": "#F44336",      # Red
        }
        return sprite_map.get(sprite_name, "#CCCCCC")
    
    def hex_to_rgb(self, hex_color: str) -> Tuple[int, int, int]:
        """Convert hex color to RGB tuple."""
        hex_color = hex_color.lstrip('#')
        if len(hex_color) == 6:
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        return (0, 0, 0)
    
    def ensure_window(self):
        """Ensure the graphics window exists."""
        if not TKINTER_AVAILABLE:
            print("Error: tkinter not available. Cannot create graphics window.")
            return False
            
        if self.window is None:
            self.window = tk.Tk()
            self.window.title("Raindrop Graphics")
            self.window.geometry(f"{self.window_size[0]}x{self.window_size[1]}")
            
            # Ensure window is resizable and draggable
            self.window.resizable(True, True)
            
            self.canvas = tk.Canvas(self.window, width=self.window_size[0], 
                                   height=self.window_size[1], bg="white")
            self.canvas.pack(fill=tk.BOTH, expand=True)
            
            # Handle window close
            def on_closing():
                self.window.destroy()
                self.window = None
                self.canvas = None
                if self.interpreter:
                    self.interpreter.running = False
            
            self.window.protocol("WM_DELETE_WINDOW", on_closing)
            
            # Ensure window can be dragged by making sure it's not overridden
            # The window should be draggable by default, but we'll make sure
            try:
                # On Windows, ensure the window is properly set up
                self.window.update_idletasks()
            except:
                pass
        
        return True
    
    def add_button(self, x: float, y: float, sprite: str, size: float, func_name: str):
        """Add a button to the render queue."""
        try:
            x, y, size = float(x), float(y), float(size)
            self.render_queue.append({
                "type": "button",
                "x": x,
                "y": y,
                "sprite": sprite,
                "size": size,
                "func": func_name
            })
        except ValueError:
            print(f"Error: Invalid button parameters at line {self.interpreter.current_line + 1}")
    
    def add_sprite(self, x: float, y: float, sprite: str, size: float):
        """Add a sprite to the render queue."""
        try:
            x, y, size = float(x), float(y), float(size)
            self.render_queue.append({
                "type": "sprite",
                "x": x,
                "y": y,
                "sprite": sprite,
                "size": size
            })
        except ValueError:
            print(f"Error: Invalid sprite parameters at line {self.interpreter.current_line + 1}")
    
    def start_render(self):
        """Start rendering all objects in the render queue."""
        if not self.ensure_window():
            return
        
        if self.canvas is None:
            return
        
        # Clear existing rendered objects (except text)
        for obj in self.rendered_objects:
            try:
                self.canvas.delete(obj)
            except:
                pass
        self.rendered_objects.clear()
        
        # Render all queued objects
        for item in self.render_queue:
            if item["type"] == "button":
                self._render_button(item)
            elif item["type"] == "sprite":
                self._render_sprite(item)
        
        # Set up a global canvas click handler to check all buttons
        # Only bind once to avoid multiple bindings interfering with dragging
        if self.canvas and not hasattr(self, '_canvas_click_bound'):
            def canvas_click_handler(event):
                print(f"[DEBUG] Canvas clicked at ({event.x}, {event.y})")
                print(f"[DEBUG] Button registry has {len(self.button_registry)} buttons")
                # Check all buttons in the registry
                for btn_info in self.button_registry:
                    print(f"[DEBUG] Checking button: bounds=({btn_info['x1']}, {btn_info['y1']}) to ({btn_info['x2']}, {btn_info['y2']}), func='{btn_info['func']}'")
                    if (btn_info["x1"] <= event.x <= btn_info["x2"] and 
                        btn_info["y1"] <= event.y <= btn_info["y2"]):
                        func_name = btn_info["func"]
                        print(f"[DEBUG] Canvas click detected button '{func_name}' at ({event.x}, {event.y})")
                        print(f"[DEBUG] Available functions: {list(self.interpreter.functions.keys())}")
                        if func_name in self.interpreter.functions:
                            print(f"[DEBUG] Executing function: {func_name}")
                            self.interpreter.execute_function(func_name)
                            print(f"[DEBUG] Function execution call completed")
                        else:
                            print(f"[ERROR] Function '{func_name}' not in functions dictionary!")
                        return  # Stop checking after first match
            
            # Bind canvas click handler (this will work even if tag binding doesn't)
            # Use add=False to replace any existing binding
            self.canvas.bind("<Button-1>", canvas_click_handler, add=False)
            self._canvas_click_bound = True
        
        # Update the window (use update_idletasks to avoid resetting position)
        self.window.update_idletasks()
    
    def _render_button(self, item: Dict[str, Any]):
        """Render a button on the canvas."""
        if self.canvas is None:
            return
        
        x, y = item["x"], item["y"]
        size = item["size"]
        sprite = item["sprite"]
        func_name = item["func"]
        color = self.get_sprite_color(sprite)
        
        # Calculate button bounds
        half_size = size / 2
        x1, y1 = x - half_size, y - half_size
        x2, y2 = x + half_size, y + half_size
        
        # Create button rectangle
        button_id = self.canvas.create_rectangle(
            x1, y1, x2, y2,
            fill=color,
            outline="black",
            width=2
        )
        self.rendered_objects.append(button_id)
        
        # Store button info for click detection
        button_info = {
            "id": button_id,
            "x1": x1, "y1": y1, "x2": x2, "y2": y2,
            "func": func_name
        }
        self.button_registry.append(button_info)
        
        # Add click handler directly to the button
        def on_button_click(event):
            print(f"[DEBUG] Click detected at ({event.x}, {event.y}), button bounds: ({x1}, {y1}) to ({x2}, {y2})")
            # Check if click is within button bounds
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                print(f"[DEBUG] Click is within button bounds! Calling function: {func_name}")
                # Check if function exists and execute it
                if func_name in self.interpreter.functions:
                    print(f"[DEBUG] Function found, executing...")
                    self.interpreter.execute_function(func_name)
                    print(f"[DEBUG] Function execution completed")
                else:
                    print(f"[WARNING] Function '{func_name}' not found when button was clicked")
                    print(f"[DEBUG] Available functions: {list(self.interpreter.functions.keys())}")
            else:
                print(f"[DEBUG] Click is outside button bounds")
        
        # Bind click to the button rectangle
        self.canvas.tag_bind(button_id, "<Button-1>", on_button_click)
        print(f"[DEBUG] Button bound with function '{func_name}' at ({x}, {y}), size {size}")
        
        # Visual feedback
        self.canvas.tag_bind(button_id, "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind(button_id, "<Leave>", lambda e: self.canvas.config(cursor=""))
    
    def _render_sprite(self, item: Dict[str, Any]):
        """Render a sprite on the canvas."""
        if self.canvas is None:
            return
        
        x, y = item["x"], item["y"]
        size = item["size"]
        sprite = item["sprite"]
        color = self.get_sprite_color(sprite)
        
        # Calculate sprite bounds
        half_size = size / 2
        x1, y1 = x - half_size, y - half_size
        x2, y2 = x + half_size, y + half_size
        
        # Create sprite rectangle
        sprite_id = self.canvas.create_rectangle(
            x1, y1, x2, y2,
            fill=color,
            outline="black",
            width=1
        )
        self.rendered_objects.append(sprite_id)
    
    def clear_render(self, clear_queue: bool = False):
        """Clear all rendered objects from screen."""
        if self.canvas is not None:
            for obj in self.rendered_objects:
                try:
                    self.canvas.delete(obj)
                except:
                    pass
            self.rendered_objects.clear()
            self.window.update()
        
        if clear_queue:
            self.render_queue.clear()
    
    def delete_render(self, queue_index: int):
        """Delete a specific item from the render queue (1-based index)."""
        try:
            index = int(queue_index) - 1  # Convert to 0-based
            if 0 <= index < len(self.render_queue):
                self.render_queue.pop(index)
            else:
                print(f"Warning: Invalid render queue index {queue_index} at line {self.interpreter.current_line + 1}")
        except ValueError:
            print(f"Error: Invalid render queue index '{queue_index}' at line {self.interpreter.current_line + 1}")
    
    def render_text(self, text: str, x: float, y: float, text_size: float = 12, 
                   hex_color: str = "#000000", alignment: str = "left"):
        """Render text instantly on the canvas."""
        if not self.ensure_window():
            return
        
        if self.canvas is None:
            return
        
        try:
            x, y = float(x), float(y)
            text_size = float(text_size)
            
            # Parse hex color
            if not hex_color.startswith("#"):
                hex_color = "#" + hex_color
            
            # Create font
            font_obj = tkfont.Font(size=int(text_size))
            
            # Handle alignment
            anchor = "w"  # left
            if alignment.lower() == "center":
                anchor = "center"
            elif alignment.lower() == "right":
                anchor = "e"
            
            # Render text
            text_id = self.canvas.create_text(
                x, y,
                text=text,
                font=font_obj,
                fill=hex_color,
                anchor=anchor
            )
            self.text_items.append(text_id)
            self.window.update_idletasks()
        except ValueError:
            print(f"Error: Invalid text parameters at line {self.interpreter.current_line + 1}")
    
    def clear_pen(self):
        """Clear all pen-created objects (text)."""
        if self.canvas is not None:
            for text_id in self.text_items:
                try:
                    self.canvas.delete(text_id)
                except:
                    pass
            self.text_items.clear()
            self.window.update_idletasks()
    
    def update(self):
        """Update the graphics window (call this periodically)."""
        if self.window is not None:
            try:
                # Use update_idletasks() instead of update() to avoid resetting window position
                # This processes pending events without forcing a full update that might reset geometry
                self.window.update_idletasks()
                # Process pending function calls
                while self.pending_function_calls:
                    func_name = self.pending_function_calls.pop(0)
                    if func_name in self.interpreter.functions:
                        # Execute function by jumping to it
                        self.interpreter.execute_function(func_name)
            except:
                pass


class RaindropInterpreter:
    def __init__(self):
        self.variables: Dict[str, str] = {}
        self.functions: Dict[str, int] = {}  # function name -> line number
        self.lines: List[str] = []
        self.current_line = 0
        self.running = True
        self.graphics = GraphicsManager(self)
        self.call_stack: List[Dict[str, Any]] = []  # Stack to track function calls for return
        self.should_return = False  # Flag to indicate return was called
        
    def parse_file(self, filename: str) -> List[str]:
        """Parse a .drop file and return list of non-empty, non-comment lines."""
        with open(filename, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        parsed_lines = []
        for line_num, line in enumerate(lines, 1):
            # Remove trailing whitespace
            line = line.rstrip()
            
            # Skip empty lines
            if not line:
                parsed_lines.append("")
                continue
            
            # Skip comments
            if line.startswith("#"):
                parsed_lines.append("")
                continue
            
            parsed_lines.append(line)
        
        return parsed_lines
    
    def substitute_variables(self, text: str) -> str:
        """Replace %varname% with variable values."""
        def replace_var(match):
            var_name = match.group(1)
            return self.variables.get(var_name, f"%{var_name}%")
        
        return re.sub(r'%([^%]+)%', replace_var, text)
    
    def strip_optional_parens(self, text: str) -> str:
        """Strip parentheses from text if present. Makes parentheses optional."""
        if not text:
            return text
        text = text.strip()
        if len(text) >= 2 and text.startswith("(") and text.endswith(")"):
            return text[1:-1]
        return text
    
    def parse_command(self, line: str) -> Tuple[str, List[str]]:
        """Parse a command line into command and arguments."""
        if not line:
            return ("", [])
        
        parts = line.split(">")
        command = parts[0]
        args = [self.substitute_variables(arg) for arg in parts[1:]]
        return (command, args)
    
    def execute_command(self, command: str, args: List[str]) -> None:
        """Execute a single command."""
        if not command:
            return
        
        if command == "var":
            self.handle_var(args)
        elif command == "log":
            self.handle_log(args)
        elif command == "exit":
            self.running = False
        elif command == "jump":
            self.handle_jump(args)
        elif command == "if":
            self.handle_if(args)
        elif command == "func":
            self.handle_func(args)
        elif command == "prompt":
            self.handle_prompt(args)
        elif command == "set":
            self.handle_set(args)
        elif command == "wait":
            self.handle_wait(args)
        elif command == "math.add":
            self.handle_math_add(args)
        elif command == "math.sub":
            self.handle_math_sub(args)
        elif command == "math.mul":
            self.handle_math_mul(args)
        elif command == "math.div":
            self.handle_math_div(args)
        elif command == "return":
            self.handle_return(args)
        elif command.startswith("graphics."):
            self.handle_graphics(command, args)
        elif command.startswith(":"):
            # Function definition marker
            func_name = command[1:]
            self.functions[func_name] = self.current_line
        else:
            print(f"Warning: Unknown command '{command}' at line {self.current_line + 1}")
    
    def handle_var(self, args: List[str]) -> None:
        """Handle var>[varname]>[varvalue]"""
        if len(args) < 2:
            print(f"Error: var command requires 2 arguments at line {self.current_line + 1}")
            return
        
        var_name = args[0]
        # Remove parentheses from value if present (optional)
        var_value = self.strip_optional_parens(args[1])
        self.variables[var_name] = var_value
    
    def handle_log(self, args: List[str]) -> None:
        """Handle log>[logtype]>[message]"""
        if len(args) < 2:
            print(f"Error: log command requires 2 arguments at line {self.current_line + 1}")
            return
        
        log_type = args[0].lower()
        message = args[1]
        
        if log_type == "info":
            print(f"[INFO] {message}")
        elif log_type == "warning":
            print(f"[WARNING] {message}")
        elif log_type == "error":
            print(f"[ERROR] {message}", file=sys.stderr)
        else:
            print(f"Warning: Unknown log type '{log_type}' at line {self.current_line + 1}")
    
    def handle_jump(self, args: List[str]) -> None:
        """Handle jump>[jumpline]"""
        if len(args) < 1:
            print(f"Error: jump command requires 1 argument at line {self.current_line + 1}")
            return
        
        try:
            target_line = int(args[0]) - 1  # Convert to 0-based index
            if 0 <= target_line < len(self.lines):
                self.current_line = target_line - 1  # Will be incremented in main loop
            else:
                print(f"Error: Invalid jump target {target_line + 1} at line {self.current_line + 1}")
        except ValueError:
            print(f"Error: jump target must be a number at line {self.current_line + 1}")
    
    def handle_if(self, args: List[str]) -> None:
        """Handle if>[condition]>[funcname]"""
        if len(args) < 2:
            print(f"Error: if command requires 2 arguments at line {self.current_line + 1}")
            return
        
        condition = args[0]
        func_name = args[1]
        
        # Parse condition (currently only supports =)
        if "=" in condition:
            left, right = condition.split("=", 1)
            left = left.strip()
            right = right.strip()
            
            if left == right:
                # Condition is true, jump to function
                if func_name in self.functions:
                    self.current_line = self.functions[func_name] - 1  # Will be incremented
                else:
                    print(f"Warning: Function '{func_name}' not found at line {self.current_line + 1}")
        else:
            print(f"Warning: Only '=' condition is supported at line {self.current_line + 1}")
    
    def handle_func(self, args: List[str]) -> None:
        """Handle func>[funcname]"""
        if len(args) < 1:
            print(f"Error: func command requires 1 argument at line {self.current_line + 1}")
            return
        
        func_name = args[0]
        if func_name in self.functions:
            # Use execute_function to support return command properly
            self.execute_function(func_name)
        else:
            print(f"Warning: Function '{func_name}' not found at line {self.current_line + 1}")
    
    def handle_prompt(self, args: List[str]) -> None:
        """Handle prompt>[question]>[returnvariable]"""
        if len(args) < 2:
            print(f"Error: prompt command requires 2 arguments at line {self.current_line + 1}")
            return
        
        question = args[0]
        return_var = args[1]
        
        try:
            answer = input(f"{question} ")
            self.variables[return_var] = answer
        except (EOFError, KeyboardInterrupt):
            self.running = False
    
    def handle_set(self, args: List[str]) -> None:
        """Handle set>[varname]>[varvalue]"""
        if len(args) < 2:
            print(f"Error: set command requires 2 arguments at line {self.current_line + 1}")
            return
        
        var_name = args[0]
        var_value = args[1]
        self.variables[var_name] = var_value
    
    def handle_wait(self, args: List[str]) -> None:
        """Handle wait>[seconds] - seconds is optional, defaults to 0"""
        if len(args) < 1:
            # Default to 0 seconds if no argument provided
            return
        
        # Remove parentheses if present (optional)
        seconds_str = self.strip_optional_parens(args[0])
        try:
            seconds = float(seconds_str)
            time.sleep(seconds)
        except ValueError:
            print(f"Warning: Invalid wait time '{seconds_str}' at line {self.current_line + 1}")
    
    def handle_math_add(self, args: List[str]) -> None:
        """Handle math.add>[first]>[second]>[returnvar]"""
        if len(args) < 3:
            print(f"Error: math.add requires 3 arguments at line {self.current_line + 1}")
            return
        
        try:
            first = float(args[0])
            second = float(args[1])
            return_var = args[2]
            result = first + second
            self.variables[return_var] = str(result)
        except ValueError:
            print(f"Error: math.add requires numeric arguments at line {self.current_line + 1}")
    
    def handle_math_sub(self, args: List[str]) -> None:
        """Handle math.sub>[first]>[second]>[returnvar]"""
        if len(args) < 3:
            print(f"Error: math.sub requires 3 arguments at line {self.current_line + 1}")
            return
        
        try:
            first = float(args[0])
            second = float(args[1])
            return_var = args[2]
            result = first - second
            self.variables[return_var] = str(result)
        except ValueError:
            print(f"Error: math.sub requires numeric arguments at line {self.current_line + 1}")
    
    def handle_math_mul(self, args: List[str]) -> None:
        """Handle math.mul>[first]>[second]>[returnvar]"""
        if len(args) < 3:
            print(f"Error: math.mul requires 3 arguments at line {self.current_line + 1}")
            return
        
        try:
            first = float(args[0])
            second = float(args[1])
            return_var = args[2]
            result = first * second
            self.variables[return_var] = str(result)
        except ValueError:
            print(f"Error: math.mul requires numeric arguments at line {self.current_line + 1}")
    
    def handle_math_div(self, args: List[str]) -> None:
        """Handle math.div>[first]>[second]>[returnvar]"""
        if len(args) < 3:
            print(f"Error: math.div requires 3 arguments at line {self.current_line + 1}")
            return
        
        try:
            first = float(args[0])
            second = float(args[1])
            if second == 0:
                print(f"Error: Division by zero at line {self.current_line + 1}")
                return
            return_var = args[2]
            result = first / second
            self.variables[return_var] = str(result)
        except ValueError:
            print(f"Error: math.div requires numeric arguments at line {self.current_line + 1}")
    
    def handle_graphics(self, command: str, args: List[str]) -> None:
        """Handle graphics commands."""
        if command == "graphics.button":
            self.handle_graphics_button(args)
        elif command == "graphics.sprite":
            self.handle_graphics_sprite(args)
        elif command == "graphics.startrender":
            self.handle_graphics_startrender(args)
        elif command == "graphics.clearrender":
            self.handle_graphics_clearrender(args)
        elif command == "graphics.deleterender":
            self.handle_graphics_deleterender(args)
        elif command == "graphics.text":
            self.handle_graphics_text(args)
        elif command == "graphics.penclear":
            self.handle_graphics_penclear(args)
        else:
            print(f"Warning: Unknown graphics command '{command}' at line {self.current_line + 1}")
    
    def handle_graphics_button(self, args: List[str]) -> None:
        """Handle graphics.button>[xpos]>[ypos]>[sprite]>[size]>[func]"""
        if len(args) < 5:
            print(f"Error: graphics.button requires 5 arguments at line {self.current_line + 1}")
            return
        
        xpos, ypos, sprite, size, func = args[0], args[1], args[2], args[3], args[4]
        self.graphics.add_button(xpos, ypos, sprite, size, func)
    
    def handle_graphics_sprite(self, args: List[str]) -> None:
        """Handle graphics.sprite>[xpos]>[ypos]>[sprite]>[size]"""
        if len(args) < 4:
            print(f"Error: graphics.sprite requires 4 arguments at line {self.current_line + 1}")
            return
        
        xpos, ypos, sprite, size = args[0], args[1], args[2], args[3]
        self.graphics.add_sprite(xpos, ypos, sprite, size)
    
    def handle_graphics_startrender(self, args: List[str]) -> None:
        """Handle graphics.startrender"""
        self.graphics.start_render()
        # Update window to process events
        self.graphics.update()
    
    def handle_graphics_clearrender(self, args: List[str]) -> None:
        """Handle graphics.clearrender>[clearrenderqueue] - clearrenderqueue is optional, defaults to false"""
        clear_queue = False
        if len(args) >= 1:
            clear_arg = self.strip_optional_parens(args[0]).lower()
            clear_queue = clear_arg in ("true", "1", "yes")
        self.graphics.clear_render(clear_queue)
    
    def handle_graphics_deleterender(self, args: List[str]) -> None:
        """Handle graphics.deleterender>[renderqueueline]"""
        if len(args) < 1:
            print(f"Error: graphics.deleterender requires 1 argument at line {self.current_line + 1}")
            return
        
        queue_index = args[0]
        self.graphics.delete_render(queue_index)
    
    def handle_graphics_text(self, args: List[str]) -> None:
        """Handle graphics.text>[text]>[xpos]>[ypos]>[textsize]>[hexcolor]>[alignment]
        text and xpos are required, others are optional with defaults"""
        if len(args) < 2:
            print(f"Error: graphics.text requires at least 2 arguments (text and xpos) at line {self.current_line + 1}")
            return
        
        text = args[0]
        xpos = float(args[1]) if len(args) > 1 else 0
        ypos = float(args[2]) if len(args) > 2 else 0
        # Optional parameters - strip parentheses if present
        text_size = float(self.strip_optional_parens(args[3])) if len(args) > 3 and args[3].strip() else 12
        hex_color = self.strip_optional_parens(args[4]) if len(args) > 4 and args[4].strip() else "#000000"
        alignment = self.strip_optional_parens(args[5]) if len(args) > 5 and args[5].strip() else "left"
        
        self.graphics.render_text(text, xpos, ypos, text_size, hex_color, alignment)
    
    def handle_graphics_penclear(self, args: List[str]) -> None:
        """Handle graphics.penclear"""
        self.graphics.clear_pen()
    
    def handle_return(self, args: List[str]) -> None:
        """Handle return command - exits current function and returns to caller."""
        if len(self.call_stack) == 0:
            print(f"Warning: return called outside of a function at line {self.current_line + 1}")
            return
        
        # Set flag to exit function execution
        self.should_return = True
    
    def execute_function(self, func_name: str) -> None:
        """Execute a function by name. Used for button callbacks."""
        print(f"[DEBUG] execute_function called with: '{func_name}'")
        print(f"[DEBUG] Functions available: {list(self.functions.keys())}")
        if func_name not in self.functions:
            print(f"[ERROR] Function '{func_name}' not found. Available functions: {list(self.functions.keys())}")
            return
        
        # Save current state to call stack
        call_state = {
            "line": self.current_line,
            "running": self.running
        }
        self.call_stack.append(call_state)
        
        # Jump to function and execute (skip the function definition line itself)
        func_line = self.functions[func_name]
        print(f"[DEBUG] Function '{func_name}' found at line {func_line}")
        self.current_line = func_line + 1  # Start AFTER the function definition line
        self.running = True
        self.should_return = False  # Reset return flag
        print(f"[DEBUG] Starting execution at line {self.current_line}, total lines: {len(self.lines)}")
        
        # Execute until we hit the end, another function definition, or return
        max_iterations = 1000
        iteration_count = 0
        
        while self.running and self.current_line < len(self.lines) and iteration_count < max_iterations and not self.should_return:
            line = self.lines[self.current_line]
            print(f"[DEBUG] Executing line {self.current_line + 1}: {line[:50] if line else '(empty)'}")
            
            if line:
                command, args = self.parse_command(line)
                print(f"[DEBUG] Parsed command: '{command}', args: {args}")
                
                # Stop if we hit another function definition
                if command.startswith(":"):
                    print(f"[DEBUG] Hit function definition, stopping")
                    break
                
                # Execute command
                print(f"[DEBUG] About to execute command: {command}")
                self.execute_command(command, args)
                print(f"[DEBUG] Command executed")
                
                # Check if return was called
                if self.should_return:
                    print(f"[DEBUG] Return called, exiting function")
                    break
            
            # Update graphics window periodically to show changes
            self.graphics.update()
            
            self.current_line += 1
            iteration_count += 1
        
        print(f"[DEBUG] Function execution loop ended. Iterations: {iteration_count}, current_line: {self.current_line}")
        
        # Restore state from call stack
        if self.call_stack:
            saved_state = self.call_stack.pop()
            self.current_line = saved_state["line"]
            self.running = saved_state["running"]
        else:
            # Fallback if call stack is empty (shouldn't happen)
            self.running = False
        
        # Reset return flag
        self.should_return = False
        
        # Force graphics update after function execution
        self.graphics.update()
    
    def run(self, filename: str) -> None:
        """Run a .drop file."""
        self.lines = self.parse_file(filename)
        
        # First pass: identify function definitions
        for line_num, line in enumerate(self.lines):
            if line.startswith(":"):
                func_name = line[1:].strip()
                self.functions[func_name] = line_num
        
        # Second pass: execute program
        self.current_line = 0
        max_iterations = 10000  # Prevent infinite loops
        iteration_count = 0
        
        while self.running and self.current_line < len(self.lines) and iteration_count < max_iterations:
            line = self.lines[self.current_line]
            
            if line:
                command, args = self.parse_command(line)
                
                # Skip function definition markers during execution
                if command.startswith(":"):
                    # Skip the function definition line and all lines until next function or end
                    # Find the next function definition or end of file
                    next_func_line = len(self.lines)
                    for i in range(self.current_line + 1, len(self.lines)):
                        if self.lines[i].strip().startswith(":"):
                            next_func_line = i
                            break
                    # Jump to the line after the function body
                    self.current_line = next_func_line
                    continue
                
                self.execute_command(command, args)
            
            # Update graphics window periodically
            self.graphics.update()
            
            self.current_line += 1
            iteration_count += 1
        
        if iteration_count >= max_iterations:
            print("Error: Maximum iterations reached. Possible infinite loop.")
        
        # Keep window open if graphics were used
        if self.graphics.window is not None:
            try:
                # Use after() to periodically check for button clicks and update
                # Use a longer interval to avoid interfering with window dragging
                def check_events():
                    if self.graphics.window is not None:
                        # Only process events, don't force full update that resets position
                        try:
                            self.graphics.window.update_idletasks()
                            # Process pending function calls
                            while self.graphics.pending_function_calls:
                                func_name = self.graphics.pending_function_calls.pop(0)
                                if func_name in self.functions:
                                    self.execute_function(func_name)
                        except:
                            pass
                        self.graphics.window.after(50, check_events)  # Check every 50ms (less frequent)
                
                check_events()
                self.graphics.window.mainloop()
            except:
                pass


def main():
    if len(sys.argv) < 2:
        print("Usage: python raindrop.py <filename.drop>")
        sys.exit(1)
    
    filename = sys.argv[1]
    if not filename.endswith(".drop"):
        print("Warning: File does not end with .drop extension")
    
    interpreter = RaindropInterpreter()
    interpreter.run(filename)


if __name__ == "__main__":
    main()

