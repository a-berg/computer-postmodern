# AMS mathematical alphabets

The three Type 1 files are unmodified copies from the TeX Live installation, located with kpsewhich in fonts/type1/public/amsfonts. The [AMSFonts collection](https://ctan.org/pkg/amsfonts) supplies the [SIL Open Font License 1.1](OFL.txt) copied from doc/fonts/amsfonts. See [SHA256SUMS](SHA256SUMS) for exact inputs. The project keeps the AMS font notices and Reserved Font Names.

| File | Version | Role |
| --- | --- | --- |
| msbm10.pfb | 003.002 | Double-struck capitals |
| eufm10.pfb | 003.003 | Euler Fraktur capitals and small letters |
| eufb10.pfb | 003.003 | Bold Euler Fraktur capitals and small letters |

Copyright (c) 1997, 2009 American Mathematical Society (<http://www.ams.org>), with Reserved Font Name MSBM10.

Copyright (c) 1997, 2009, 2011 American Mathematical Society (<http://www.ams.org>), with Reserved Font Names EUFM10 and EUFB10.

The [alphabet builder](../../../scripts/math_alphabets.py) verifies the inputs, selects only the listed letters, converts cubic outlines to quadratic curves at 4,000 units per em, adapts sidebearings and adds restrained grade variation. Double-struck digits and small letters are original CPM derivatives of CM Bold Extended. Distribute this notice and the AMS license with the derived math fonts, along with the project license and the CM notices. The new family uses its own names.
