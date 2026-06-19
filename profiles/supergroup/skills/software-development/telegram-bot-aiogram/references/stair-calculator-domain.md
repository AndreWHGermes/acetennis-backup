# Stair Calculator Domain Knowledge

## Data Model

### StairConfig (input)
```python
@dataclass
class StairConfig:
    height_mm: float           # Floor-to-floor height (mm)
    width_mm: float            # Flight width (mm)
    stair_type: str            # 'straight' | 'l_platform' | 'l_winder' | 'u_platform' | 'u_winder'
    steps_before_turn: Optional[int]
    material: str              # 'pine', 'oak', 'beech', 'larch', 'ash', 'birch'
    grade: str                 # 'standard', 'comfort', 'luxe'
    finish: str                # 'none', 'lacquer', 'tint_lacquer', 'sample'
    assembly: str              # 'none', 'local', 'turnkey'
```

### StairResult (output)
```python
@dataclass
class StairResult:
    step_count: int
    riser_height: float        # Actual riser (mm)
    tread_depth: float         # Actual tread (mm)
    lower_flight_steps: int
    upper_flight_steps: int
    winder_steps: int
    total_length: float        # Total run length (mm)
    angle_deg: float           # Pitch angle
    safety_check: bool         # h + b ≈ 450?
    comfort_check: bool        # 600 ≤ 2h + b ≤ 650?
    headroom_check: bool       # ≥ 1900?
    narrow_check: bool         # Winder narrow point ≥ 100mm?
    config_string: str         # stairwork.ru compatible format
```

## GOST Formulas

| Check | Formula | Target Range |
|-------|---------|-------------|
| Safety | h + b | 425–475 (target 450) |
| Comfort | 2h + b | 600–650 |
| Headroom | clearance | ≥ 1900mm (≥ 2000 preferred) |
| Winder narrow point | minimum width | ≥ 100mm |
| Pitch angle | atan2(h, b) | 25°–40° (optimal 30°–35°) |

**h** = riser height (120–220mm, optimal ~180mm)
**b** = tread depth (220–350mm)

## Config String Format (stairwork.ru compatible)

```
{type}{height}-{step_count}/{riser}_{width}_{tread}({tread})-{lower_steps}-({winder_steps})-({upper_steps})
```

Types: P=straight, G=corner (L-shape), Pobr=U-shape

Example: `G2700-15/180_900_270(270)-6-(4)-(5)` = L-shape, 2700mm height, 15 steps, 180mm riser, 900mm width, 270mm tread, 270mm winder tread, 6 lower steps, 4 winder, 5 upper.

## Material Price Tables (per step, rubles)

| Material | Construct | Tread | Railing/m |
|----------|-----------|-------|-----------|
| Pine/Spruce | 3,000 | 2,000 | 5,000 |
| Larch | 4,200 | 3,200 | 7,000 |
| Oak | 6,500 | 5,000 | 10,000 |
| Beech | 5,000 | 4,000 | 8,500 |
| Ash | 5,500 | 4,500 | 9,000 |
| Birch | 3,500 | 2,500 | 5,500 |

## Grade/Finish/Type Coefficients

- **Grade**: standard=1.0, comfort=0.85, luxe=1.30
- **Finish**: none=0.90, lacquer=1.0, tint+lacquer=1.15, sample=1.20
- **Type**: straight=1.0, l_platform=1.15, l_winder=1.20, u_platform=1.25, u_winder=1.35
- **Assembly**: none=0, local=30,000, turnkey=50,000
- **Assembly discount**: 5% off (construct + railing)
