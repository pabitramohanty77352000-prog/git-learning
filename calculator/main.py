import tkinter as tk


# =========================================================
# PYTHON CALCULATOR
# Project: Calculator GUI using Python Tkinter
# =========================================================


# ---------------------------------------------------------
# Main Window
# ---------------------------------------------------------

root = tk.Tk()

root.title("Python Calculator")

root.geometry("380x600")

root.resizable(False, False)

root.configure(bg="#111111")


# ---------------------------------------------------------
# Colors
# ---------------------------------------------------------

BACKGROUND = "#111111"

DISPLAY_BG = "#202020"

NUMBER_BUTTON = "#292929"

SPECIAL_BUTTON = "#505050"

OPERATOR_BUTTON = "#ff9500"

EQUAL_BUTTON = "#34c759"

CLEAR_BUTTON = "#ff3b30"

TEXT_COLOR = "#ffffff"


# ---------------------------------------------------------
# Calculator Display
# ---------------------------------------------------------

display = tk.Entry(

    root,

    font=("Arial", 30),

    bg=DISPLAY_BG,

    fg=TEXT_COLOR,

    insertbackground=TEXT_COLOR,

    justify="right",

    bd=0,

    relief="flat"

)

display.pack(

    padx=20,

    pady=(30, 20),

    ipady=20,

    fill="x"

)

display.insert(0, "0")


# ---------------------------------------------------------
# Display Functions
# ---------------------------------------------------------

def add_to_display(value):

    current = display.get()

    # Remove the initial zero
    if current == "0":
        display.delete(0, tk.END)

    # Remove zero after an operator
    elif current.endswith(("+", "-", "×", "÷", "(")):
        if value == "0":
            pass

    display.insert(tk.END, value)


def clear_display():

    display.delete(0, tk.END)

    display.insert(0, "0")


def backspace():

    current = display.get()

    if len(current) > 1:

        display.delete(

            len(current) - 1,

            tk.END

        )

    else:

        clear_display()


# ---------------------------------------------------------
# Calculate
# ---------------------------------------------------------

def calculate():

    try:

        expression = display.get()

        expression = expression.replace("×", "*")

        expression = expression.replace("÷", "/")

        expression = expression.replace("%", "/100")

        result = eval(expression, {"__builtins__": None}, {})

        if isinstance(result, float):

            if result.is_integer():

                result = int(result)

            else:

                result = round(result, 10)

        display.delete(0, tk.END)

        display.insert(0, str(result))

    except ZeroDivisionError:

        display.delete(0, tk.END)

        display.insert(0, "Cannot divide by zero")

    except:

        display.delete(0, tk.END)

        display.insert(0, "Error")


# ---------------------------------------------------------
# Button Frame
# ---------------------------------------------------------

button_frame = tk.Frame(

    root,

    bg=BACKGROUND

)

button_frame.pack(

    padx=15,

    pady=10,

    fill="both",

    expand=True

)


# ---------------------------------------------------------
# Button Creation Function
# ---------------------------------------------------------

def create_button(

    text,

    row,

    column,

    command,

    color=NUMBER_BUTTON

):

    button = tk.Button(

        button_frame,

        text=text,

        command=command,

        font=("Arial", 18, "bold"),

        bg=color,

        fg=TEXT_COLOR,

        activebackground="#666666",

        activeforeground=TEXT_COLOR,

        bd=0,

        relief="flat",

        cursor="hand2"

    )

    button.grid(

        row=row,

        column=column,

        padx=5,

        pady=5,

        sticky="nsew"

    )

    return button


# ---------------------------------------------------------
# Calculator Buttons
# ---------------------------------------------------------


# Row 1

create_button(

    "C",

    0,

    0,

    clear_display,

    CLEAR_BUTTON

)


create_button(

    "⌫",

    0,

    1,

    backspace,

    SPECIAL_BUTTON

)


create_button(

    "%",

    0,

    2,

    lambda: add_to_display("%"),

    SPECIAL_BUTTON

)


create_button(

    "÷",

    0,

    3,

    lambda: add_to_display("÷"),

    OPERATOR_BUTTON

)


# Row 2

create_button(

    "7",

    1,

    0,

    lambda: add_to_display("7")

)


create_button(

    "8",

    1,

    1,

    lambda: add_to_display("8")

)


create_button(

    "9",

    1,

    2,

    lambda: add_to_display("9")

)


create_button(

    "×",

    1,

    3,

    lambda: add_to_display("×"),

    OPERATOR_BUTTON

)


# Row 3

create_button(

    "4",

    2,

    0,

    lambda: add_to_display("4")

)


create_button(

    "5",

    2,

    1,

    lambda: add_to_display("5")

)


create_button(

    "6",

    2,

    2,

    lambda: add_to_display("6")

)


create_button(

    "-",

    2,

    3,

    lambda: add_to_display("-"),

    OPERATOR_BUTTON

)


# Row 4

create_button(

    "1",

    3,

    0,

    lambda: add_to_display("1")

)


create_button(

    "2",

    3,

    1,

    lambda: add_to_display("2")

)


create_button(

    "3",

    3,

    2,

    lambda: add_to_display("3")

)


create_button(

    "+",

    3,

    3,

    lambda: add_to_display("+"),

    OPERATOR_BUTTON

)


# Row 5

create_button(

    "0",

    4,

    0,

    lambda: add_to_display("0")

)


create_button(

    ".",

    4,

    1,

    lambda: add_to_display(".")

)


create_button(

    "(",

    4,

    2,

    lambda: add_to_display("("),

    SPECIAL_BUTTON

)


create_button(

    "=",

    4,

    3,

    calculate,

    EQUAL_BUTTON

)


# ---------------------------------------------------------
# Make Buttons Expand
# ---------------------------------------------------------

for column in range(4):

    button_frame.columnconfigure(

        column,

        weight=1

    )


for row in range(5):

    button_frame.rowconfigure(

        row,

        weight=1

    )



# =========================================================
# Keyboard Support
# =========================================================

def keyboard_input(event):

    key = event.char

    if key in "0123456789":

        add_to_display(key)

    elif key in "+-().":

        add_to_display(key)

    elif key == "*":

        add_to_display("×")

    elif key == "/":

        add_to_display("÷")

    elif key == "%":

        add_to_display("%")

    elif event.keysym == "Return":

        calculate()

    elif event.keysym == "BackSpace":

        backspace()

    elif event.keysym == "Escape":

        clear_display()

    # VERY IMPORTANT:
    # Stop the Entry box from receiving
    # the same keyboard character again.

    return "break"


display.bind("<Key>", keyboard_input)

# Start Calculator

root.mainloop()
# ---------------------------------------------------------
# Start Calculator
# ---------------------------------------------------------

root.mainloop()