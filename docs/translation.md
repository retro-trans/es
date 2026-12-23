# Editorial review

See the [editing guide](editing.md) for current build instructions. The English script was prepared with AI assistance and speech recognition. Human review is incomplete.

[Coverage](coverage.json) records 80-row batches, IDs without captions, unusually long cues and exclusions. Automated checks examined 647/647 movie rows and 837/837 voice rows. The two ignored tail rows E04M_168.020 and E09M_162.005 contain likely recognition noise. They retain their source position as a dash. Neither appears onscreen.

## VMU dialogue · v0.5.4

The [28 new lines](../work/translation/en/vmu.en.json) are numbered by conversation and position, from 1.1 to 9.2. The monitor operator reports the subject's condition to Dr. Otsuki. The doctor's replies assess how the dive is going.

- **Accuracy, 28/28.** Compared each line with its original bitmap in event order. The opening identifies the subject as Kusakabe. Report EBA_014 clarifies the direction of rejection in 7.2. The subject rejects the diver. In 7.4 the target is right but the method is wrong. The text leaves the specific target unnamed. In 8.2 and 9.2 the diver is approaching or reaching a layer of the subject's mind, consistent with E15_049.
- **Editorial review, 28/28.** Used “EEG” for the brain-wave readings in 3.2, 4.2, 7.3 and the repeated alarm in 9.1. Kept “brain waves” in 5.1. The doctor's brief questions in 1.2, 2.2, 3.2 and 4.2 echo the operator's reports. Kept the interrupted temperature report in 8.1 and the urgent repetition in 9.1.
- **Proofreading, 28/28.** Checked phrasing, punctuation, arrows and rendered endings. The repeated lines belong to separate events. The original image widths and sequence are unchanged.

## Issue 3 review

- Compared the original homepage text in E02A_196–197, E06_410–411 and E12_319–320. The new copy keeps the first-person voice and repeats the final line as in the original. Checked both Exit states and the banner boundary in the rendered textures.
- Compared the heading in EBA_000 and E15_048 with the later monitor report. The heading introduces the emergency dive. The later text describes its outcome. The two-line summary retains the date, police request, subject, rank and age. Both variants cut away around six seconds. The caption runs from 0.50 to 5.95 seconds.
- Checked the complete words in E02_139 and E02_140 against the two sprite records. Reviewed the reflow of all six clippings and compared the words in reading order. In-game movement, selection and CRT legibility remain open checks.

## Script review

| Stage | Work and remaining review |
| --- | --- |
| Accuracy | Compared transcripts, scenes, adjacent dialogue and selected audio. Corrected the wing and moth in E09M_079.029–031. Recovered the twin conversation in E14_3_027.006–011 and removed a spurious line over a splash in E14_053. Restored E14_5_021.007 and .015–016 from related recordings. Overlapping lines in that montage, the twin nickname, E09M_026, E09M_044, interview background chatter, newspaper details and EEP_001 remain review priorities. |
| Editorial | Distinguished formal police reports, children's stories, Kato's introduction and casual interviews. Reworded E04M_064.005 to retain the seven mysteries while improving reading time. Some lines still rely on uncertain speaker identification and segmentation. A complete independent pass in scene order is outstanding. |
| Proofreading | Rechecked name variants, cue order and duration, script character set and movie layout. [Voice timing changes](voice_timing.json) list asset, one-based row, old start/end and new start/end for 122 rows. Movie timing adjustments include E04_209.002, E12_309.005–006, EMK0_000.052 and EMK1_000.042–044 and .054. No visible cue exceeded 25 characters per second in the final scan. Full visual proofreading is pending. |

The English [glossary](../work/glossary/es.json) uses the game as primary evidence, with [cast credits](https://raido.moe/staff/dc/dc_es.html), [story reference](https://w.atwiki.jp/storytellermirror/pages/709.html), [contemporary coverage](https://game.watch.impress.co.jp/docs/20010125/es.htm), [location guide](https://xneo.jp/es-dreamcast/) and [play notes](https://sesesega.blog.fc2.com/blog-entry-588.html) as cross-checks. Some readings are provisional. Unknown attributes stay empty.
