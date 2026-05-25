import enum
import operator
import orx
import pyscroll

class InputStatus(enum.Enum):
  Activated = 1
  Held = 2

def input_status(name: str) -> InputStatus | None:
  activated = orx.input.has_been_activated(name)
  held = not activated and orx.input.is_active(name)
  if activated:
    return InputStatus.Activated
  elif held:
    return InputStatus.Held

  return None

class RepeatableInput:
  """Filter an input for repeated presses or repetition when being held"""
  def __init__(self, name: str, repeat_delay: float):
    self._INPUT_NAME = name
    self._INPUT_REPEAT_DELAY: float = repeat_delay
    self._time_since_activation: float = 0.0

  def check(self, dt: float) -> bool:
    """Check the status of this input. `dt` is the time since the last check was performed."""
    status = input_status(self._INPUT_NAME)

    if status is None:
      return False

    match status:
      case InputStatus.Activated:
        self._time_since_activation = 0
        return True
      case InputStatus.Held:
        self._time_since_activation += dt
        valid = self._time_since_activation >= self._INPUT_REPEAT_DELAY
        if valid:
          self._time_since_activation = 0
        return valid

class ParameterSwitcher(pyscroll.ScrollObject):
  def __init__(self) -> None:
    input_repeat_delay = 0.2
    self._NEXT_INPUT = RepeatableInput("Next", input_repeat_delay)
    self._PREVIOUS_INPUT = RepeatableInput("Previous", input_repeat_delay)
    self._ADD_INPUT = RepeatableInput("Add", input_repeat_delay)
    self._SUBTRACT_INPUT = RepeatableInput("Subtract", input_repeat_delay)

  def on_update(self, dt: float) -> None:
    parameter_count = orx.config.get_int("ParameterCount")

    if self._NEXT_INPUT.check(dt):
      current_index = orx.config.get_int("CurrentIndex")
      orx.config.set_int("CurrentIndex", (current_index + 2) % parameter_count)

    if self._PREVIOUS_INPUT.check(dt):
      current_index = orx.config.get_int("CurrentIndex")
      orx.config.set_int("CurrentIndex", (current_index - 2) % parameter_count)

    op_add = self._ADD_INPUT.check(dt)
    op_sub = self._SUBTRACT_INPUT.check(dt)
    if op_add or op_sub:
      op = operator.add if op_add else operator.sub
      current_index = orx.config.get_int("CurrentIndex")
      parameter = orx.config.get_string("Parameters", current_index)
      parameter_delta = orx.config.get_float("Parameters", current_index + 1)
      with orx.config.Section(orx.config.get_string("TargetSection")):
        orx.config.set_float(parameter, op(orx.config.get_float(parameter), parameter_delta))

