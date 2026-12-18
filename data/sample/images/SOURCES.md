# מקור התמונות

כל התמונות לקוחות מחלק הבדיקה של המאגר
`DrBimmer/comprehensive-car-damage` ב-`Hugging Face`, ברישיון `MIT`.
המודל לא ראה אותן באימון.

השם של כל קובץ אומר מה יש בו באמת. ליד כל קובץ: השם המקורי שלו במאגר, וההסתברות לנזק שהמודל נתן (הסף: 0.236).

| קובץ | השם במאגר | ההסתברות | מה המודל אומר |
|---|---|---|---|
| `front-broken.jpg` | `F_Breakage/FB_313.jpg` | 1.00 | פגוע, נכון |
| `front-crushed.jpg` | `F_Crushed/FC_331.jpg` | 0.93 | פגוע, נכון |
| `rear-crushed.jpg` | `R_Crushed/RC_106.jpg` | 0.59 | פגוע, נכון |
| `front-clean.jpg` | `F_Normal/FN_34.jpg` | 0.01 | תקין, נכון |
| `rear-clean-1.jpg` | `R_Normal/RN_228.jpg` | 0.00 | תקין, נכון |
| `rear-clean-2.jpg` | `R_Normal/RN_265.jpg` | 0.01 | תקין, נכון |
| `rear-clean-3.jpg` | `R_Normal/RN_287.jpg` | 0.01 | תקין, נכון |
| `rear-clean-4.jpg` | `R_Normal/RN_52.jpg` | 0.50 | פגוע, **טעות** |

`rear-clean-4.jpg` נשארה בכוונה, כדי שיהיה אפשר לראות שהמודל יכול לטעות.
התמונות הן של רכבים שונים, ולא של הדגם שבמודעה.
