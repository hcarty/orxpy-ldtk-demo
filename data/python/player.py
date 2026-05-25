import orx
import pyscroll

def is_on_ground(
    pos: orx.vector.Vector,
    size: orx.vector.Vector,
    pivot: orx.vector.Vector,
    self_flag: int,
    ground_flag: int
) -> bool:
  """Use raycasts to check if an object at position `pos` is on the ground"""
  # Calculate base y position for raycasts, offset by the size and pivot
  base_y = pos.y + (size.y - pivot.y)
  # Calculate x positions for raycasts, offset by the size and pivot
  left_x = pos.x - pivot.x
  right_x = pos.x + (size.x - pivot.x)

  # Start a little bit above the base and end a little below
  start_y = base_y - 1.0
  end_y = base_y + 5.0

  # Left raycast
  hit_left = orx.object.raycast(
      orx.vector.Vector(left_x, start_y, 0),
      orx.vector.Vector(left_x, end_y, 0),
      self_flag, ground_flag, False
  )
  if hit_left:
    return True

  # Right raycast
  hit_right = orx.object.raycast(
      orx.vector.Vector(right_x, start_y, 0),
      orx.vector.Vector(right_x, end_y, 0),
      self_flag, ground_flag, False
  )
  if hit_right:
    return True

  # No hits, not on the ground
  return False

class JumpTimer:
  """Track the ability to jump with input caching and coyote time"""
  def __init__(self, config_section: str) -> None:
    self._coyote_time_remaining = 0.0
    self._input_cache_time_remaining = 0.0

  @property
  def _coyote_time(self) -> float:
    return orx.config.get_float("CoyoteTime")

  @property
  def _input_cache_time(self) -> float:
    return orx.config.get_float("InputCacheTime")

  def can_jump(self) -> bool:
    can = self._coyote_time_remaining > 0.0 and self._input_cache_time_remaining > 0.0
    if can:
      self._coyote_time_remaining = 0.0
      self._input_cache_time_remaining = 0.0
      return True
    return False

  def update(self, dt: float, jump_input: bool, on_ground: bool) -> None:
    if jump_input:
      self._input_cache_time_remaining = self._input_cache_time
    else:
      self._input_cache_time_remaining = max(self._input_cache_time_remaining - dt, 0.0)

    if on_ground:
      self._coyote_time_remaining = self._coyote_time
    else:
      self._coyote_time_remaining = max(self._coyote_time_remaining - dt, 0.0)

class Player(pyscroll.ScrollObject):
  _size: orx.vector.Vector
  """Size of the object in world coordinates"""
  _pivot: orx.vector.Vector
  """Pivot position of the object in normalized coordinates"""

  _self_collision_flag: int
  """Collision flags for raycasts from self"""
  _ground_collision_flag: int
  """Collision flags for detecting the ground with raycasts"""

  _jump_timer: JumpTimer
  """Jump timer for the player"""

  def __init__(self) -> None:
    # Object size and pivot
    self._size = orx.config.get_vector("Size")
    self._pivot = orx.config.get_vector("Pivot")

    # Collision flags
    self._self_collision_flag = orx.physics.get_collision_flag_value("player")
    self._ground_collision_flag = orx.physics.get_collision_flag_value("tile")

    # Jump timer
    self._jump_timer = JumpTimer(self.o.get_name())

  def _is_on_ground(self) -> bool:
    return is_on_ground(
      self.o.get_position(True),
      self._size,
      self._pivot,
      self._self_collision_flag,
      self._ground_collision_flag
    )

  def _add_jump(self, speed: float, dt: float) -> float:
    jump_input_activated = orx.input.has_been_activated("Jump")
    on_ground = self._is_on_ground()
    self._jump_timer.update(dt, jump_input_activated, on_ground)

    # If the player can jump, the jump speed immediately applies
    if self._jump_timer.can_jump():
      return orx.config.get_float("JumpSpeed")

    # If the player releases the jump input and is moving upwards, cut the jump short
    if not orx.input.is_active("Jump") and speed < 0:
      return speed * orx.config.get_float("JumpCutMultiplier")

    # Otherwise, return the current speed
    return speed

  def _horizontal_speed(self, speed: float, dt: float) -> float:
    direction = orx.input.get_value("Right") - orx.input.get_value("Left")

    target_speed = direction * orx.config.get_float("MoveSpeed")

    acceleration = orx.config.get_float("MoveAccel") if direction != 0 else orx.config.get_float("MoveDecel")

    # Accelerate toward the target speed
    if speed < target_speed:
      speed = min(speed + acceleration * dt, target_speed)
    else:
      speed = max(speed - acceleration * dt, target_speed)

    return speed

  def _clamp_speed(self, speed: orx.vector.Vector) -> None:
    speed_min = orx.config.get_vector("SpeedMin")
    speed_max = orx.config.get_vector("SpeedMax")
    speed.x = max(min(speed.x, speed_max.x), speed_min.x)
    speed.y = max(min(speed.y, speed_max.y), speed_min.y)

  def _apply_gravity(self, speed: orx.vector.Vector, dt: float) -> float:
    """
    Returns an updated vertical velocity affected by gravity based on the
    vertical component of `speed` and scaled by `dt`.
    """
    jump_gravity_multiplier = orx.config.get_float("JumpGravityMultiplier") if orx.input.is_active("Jump") else 1.0
    fast_fall_gravity_multiplier = orx.config.get_float("FastFallGravityMultiplier") if orx.input.is_active("FastFall") and speed.y > 0 else 1.0
    apex_multiplier = orx.config.get_float("ApexMultiplier") if abs(speed.y) < orx.config.get_float("ApexThreshold") else 1.0

    gravity = orx.config.get_float("Gravity") * jump_gravity_multiplier * fast_fall_gravity_multiplier * apex_multiplier
    result = speed.y + gravity * dt

    return result

  def _update_flip(self) -> None:
    """
    Update the horizontal graphics flip based on speed and direction. This
    should be called after anything else affecting the object's direction of
    motion.
    """
    speed = self.o.get_speed()
    flip_x, flip_y = self.o.get_flip()
    if speed.x > 0:
      flip_x = True
    elif speed.x < 0:
      flip_x = False
    self.o.set_flip(flip_x, flip_y)

  def _update_animation(self) -> None:
    """Update the animation based on the player's speed and direction"""
    speed = self.o.get_speed()
    if speed.x == 0 or not self._is_on_ground():
      self.o.set_target_anim("Idle")
    else:
      self.o.set_target_anim("Walking")

  def on_update(self, dt: float) -> None:
    speed = self.o.get_speed()

    speed.y = self._apply_gravity(speed, dt)
    speed.x = self._horizontal_speed(speed.x, dt)
    speed.y = self._add_jump(speed.y, dt)
    self._clamp_speed(speed)

    self.o.set_speed(speed)

    self._update_flip()
    self._update_animation()
