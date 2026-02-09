import hud
import ldtkimport
import miniscroll
import orx
import player

def init() -> None:
  # Register object config section names with miniscroll classes
  miniscroll.classes = {
    "LdtkMap": ldtkimport.LdtkMap,
    "Player": player.Player,
    "ParameterSwitcher": hud.ParameterSwitcher,
  }

  # Push [Main] as the default config section
  orx.config.push_section("Main")

  # Create viewports defined in [Main]
  for i in range(0, orx.config.get_list_count("ViewportList")):
    orx.viewport.create_from_config(orx.config.get_string("ViewportList", i))

  # Create the scene
  orx.object.create_from_config("Scene");

def update(dt: float) -> None:
  # Check to see if we should quit the game
  if orx.input.has_been_activated("Quit"):
    orx.close()

def camera_update(dt: float) -> None:
  # Get camera proxy control object
  with orx.config.Section("MainCamera"):
    id = orx.config.get_guid("ID")
  camera = orx.object.from_guid(id)
  if camera is not None:
    # Round camera position
    position = camera.get_position()
    position.round()
    camera.set_position(position)

# Register camera update callback
orx.on_camera_update = camera_update

# Setup engine callbacks for miniscroll
miniscroll.setup(init, update)
