Extract the following information from the given text and output it as a structured table with columns:
"Reference designators", "Quantity", "Identified MPN", "Manufacturer".

Ensure that multiple reference designators separated by commas are preserved as a single string in the "Reference designators" column.
If any field is missing or unclear, leave it blank.

### Input Data
```
A1 1 PRO-OB-440 Proant AB
C1, C3, C9 3 GRM188R60J475KE19D Murata
W√ºrth
C2 1 8.75116E+11 Elektronik
C4 1 GRM188R61E105KA12D Murata
C5, C11, C13, C19, C20, C21, C22, C23, C24, C25, C26, C27 Electronics
C28 13 GCJ188R71C104KA01D North America
C14, C15, C29, C30 4 GCM1885C1H101JA16D Murata
C17, C18 2 GPC0402101 Generic part
```

### Expected Output Format (CSV or Table)
| Reference designators | Quantity | Identified MPN        | Manufacturer     |
|----------------------|----------|----------------------|-----------------|
| A1                   | 1        | PRO-OB-440           | Proant AB       |
| C1, C3, C9           | 3        | GRM188R60J475KE19D   | Murata          |
| C2                   | 1        | 8.75116E+11          | Elektronik      |
| C4                   | 1        | GRM188R61E105KA12D   | Murata          |
| C5, C11, ... C27     |          |                      | Electronics     |
| C28                  | 13       | GCJ188R71C104KA01D   | North America   |
| C14, C15, C29, C30   | 4        | GCM1885C1H101JA16D   | Murata          |
| C17, C18             | 2        | GPC0402101           | Generic part    |

