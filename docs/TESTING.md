# Testing Hearthvault by hand

The automated tests (`python tests/smoke_test.py`) check the code against made-up backends. These checks are the
other half: a person using the real app with a real Ollama, on Windows. Work through one case at a time; when a
result isn't what's expected, report it (see the end), get it fixed, and run the case again until it passes.

Use **made-up** details in every test (names, codes, phone numbers), never real ones, so exports can be shared.

Before each round: run the installer again, restart Hearthvault, and check the version beside the name in the
sidebar.

| # | Case | Last result |
|---|------|-------------|
| 1 | Context length and speed | |
| 2 | Help search | |
| 3 | App questions in an ordinary chat | |
| 4 | Date and time | |
| 5 | Saving a memory | |
| 6 | Using a memory | |
| 7 | Export: today, folded messages, private details check | |
| 8 | Attachments: documents and pictures | |
| 9 | Web search | |
| 10 | Thinking off, Stop, Regenerate | |
| 11 | Home hub: joining and removing a device | |
| 12 | PC link | |
| 13 | Failures: Ollama stopped, model too big | |
| 14 | Install, update, restart | |
| 15 | Website and community pages | |
| 16 | Fresh eyes | |

---

## 1. Context length and speed

1. **Settings → Models**: note the **Reads at once** value for each model and the **Context length** box
   (Automatic).
2. New chat with your usual model; ask a short question.
3. In PowerShell: `ollama ps` while the model is loaded.

**Expected:** Reads at once shows a value (8k on a 6 GB card with a 4B model); the answer says **on GPU** at the
model's usual speed; `ollama ps` shows that context and 100% GPU. If it ever says "rest on CPU", the next answer
carries a note that the context was lowered (or that two models share the card).

**Report:** the model, Reads at once, the speed line under the answer, and the `ollama ps` line.

## 2. Help search

1. Open **Help** (sidebar). In the search box at the top, type: "add the laptop to the home hub", then
   "save memories", then "switch to LM Studio", then "every computer".
2. Click the first result each time.
3. If you had an **Ask Hearthvault** chat, find it in the chat list.

**Expected:** results appear as you type, without waiting for a model; the first results are the right parts of Help
(Home hub; Memories; Getting started or Backends; "Do I need Hearthvault on every computer?"). Clicking one scrolls
to that part and briefly highlights it. Words that match nothing say so. The old Ask Hearthvault chat is now an
ordinary chat: not pinned, and it can be deleted.

**Report:** any search whose first result wasn't the part you wanted (the words you typed and what came up).

## 3. App questions in an ordinary chat

1. In a normal chat, ask: "Where do I click save in the app?"
2. Wait for the answer to finish; click **Search Help for this** under it.

**Expected:** a note under the answer says the answer may get the app's buttons wrong and offers **Search Help for
this**; the button is still there when the answer is done; it opens Help with the question searched.

**Report:** the answer, and whether the button worked.

**Running out of room (on a model that reads pictures, with Context length on Automatic):** in a chat, send three
messages, each with a screenshot. If a reply runs out of room it shows as a failure that says so (with Regenerate),
never as an empty answer, and later answers don't repeat Hearthvault's notes as their own words.

## 3b. Exact prompt (translategemma)

1. New chat with **translategemma:12b**. **System prompt** → untick **Add Hearthvault's own instructions**, choose
   **directly in front of the question**, paste the prompt from ollama.com/library/translategemma with the
   placeholders filled in (English (en) to French (fr)), press Enter three times at the end (two blank lines), **Save**.
2. Send the Romeo passage (without speaker names), then a plain sentence.
3. Export the chat.

**Expected:** Web and Memory are greyed out; answers are only the French translation, with no "(Sent on…)" note
translated into it and no "can't use web tools" note; the export says "Hearthvault's own instructions: off".

**Report:** the export.

## 3g. Prompt advice

1. In the filmography chat, open **System prompt** and look at the line under the box; then paste your original long
   filmography prompt (with the time gaps and the Python date format) into it, without saving.
2. Close without saving, turn **Thinking** on, and ask for the filmography again.

**Expected:** step 1 shows the prompt's size against the model's context and its rule count; the long prompt gets
warnings (too many rules for a 9B model, arithmetic, two date formats when the all-chats prompt has one, "only the
table" against "say when you're not sure"). If the reply in step 2 runs out of room, a note says how much thinking
took; if it adds text around the table or uses other dates, notes say so.

**Report:** any warning that seems wrong or missing.

## 3f. Reading Wikipedia and long pages

1. In **Settings → Do-not-use sites**, make sure `en.wikipedia.org` isn't listed.
2. In a chat with Web on, ask for something from a long Wikipedia list, e.g. "Read the Wikipedia page List of Tim Curry
   performances and list his films from the 1990s".
3. Allow the search and the page.

**Expected:** the page card shows "Taking notes for this task: part 1 of N…" counting up, then "Read … characters in N
parts; notes taken for this task"; only one Allow for the page; Outbound requests shows the page once (maybe after a
"refused … asking once more as Hearthvault" line); Wikipedia doesn't end up on the do-not-use list; the answer
includes 1990s films from the middle of the page.

**Report:** how long the notes took, and any credit the answer missed or got wrong.

## 3e. Using Hearthvault on a phone

1. On a paired phone, open a chat.
2. Tap **⚙**, change the model or turn Web on, then tap **⚙** again.
3. Tap **☰**, pick another chat; then open Help from the list and use **☰ Chats** to get back.
4. Tap the message box and send a question.

**Expected:** the top of a chat is one short bar with the title and a summary line (model · Web · Memory); ⚙ shows
and hides the settings, and the summary follows your changes; ☰ slides the chat list in and picking a chat closes
it; the page doesn't zoom in when you tap the message box.

**Report:** anything that's hard to reach or tap, with a screenshot.

## 3d. Finding the hub: hearthvault.local and the QR code

1. On the hub PC: Settings → Home hub, with the hub on. The address list should start with
   `http://hearthvault.local:8780`, with a QR code below it.
2. On another Windows PC, open `http://hearthvault.local:8780`.
3. On a phone on the home Wi-Fi, point the camera at the QR code and open the link. If it's an iPhone, also try
   `http://hearthvault.local:8780` in Safari.

4. On the phone, after it's paired: scan the QR code again (or open the link from a message).
5. Pair the same device again at the same address.

**Expected:** each opens the "Hearthvault on <hub>" pairing page (or Hearthvault itself on a paired device). If
Settings says the name isn't available, report its message. Step 4 opens Hearthvault, not the pairing page. In
the hub's device list, the **Opened at** column shows the address each device used, and step 5 replaces that
device's row instead of adding one.

**Report:** which devices opened the name, which needed the number address, and whether the QR code scanned.

## 3c. Check for updates and Update now (Windows)

1. On a PC that hasn't been updated for a while: **Settings → Updates → Check for updates**.
2. Click **Update now**, then again to confirm.

**Expected:** step 1 says a newer version or newer changes are available and lists what's new, and Outbound
requests shows a GitHub "update" line; nothing is installed yet. Step 2 opens a PowerShell window running the
installer, which stops Hearthvault, updates it and starts it again; the page reloads with the new version beside the
name. On an up-to-date PC, step 1 says "You have the latest" and shows no Update button.

**Report:** whether the installer window opened and Hearthvault came back by itself (and anything the window said).

## 4. Date and time

1. With **Web: off**, ask: "What day of the week is Christmas this year?" and "How many days until New Year?"

**Expected:** correct for this year; the model doesn't say it's 2023 and doesn't repeat the "Sent on…" line unasked.
In answers to other questions it doesn't mention the date at all.

**Report:** the answers.

## 5. Saving a memory

1. **Start fresh** in a test chat. Send a made-up fact **without** "remember" (for example the Emma Lindqvist test
   message).
2. Then: "Remember that Emma Lindqvist has a peanut allergy." Edit the card (try **About: One person**), click
   **Save memory**.
3. Ask: "How do I find my memories?"

**Expected:** step 1: no card, no claim that anything was saved; if it suggests keeping it, it points to
"Remember that…" or **Remember…**. Step 2: a card appears; after Save, a short confirmation (no long thinking about
whether it may say so); the card shows no "null". Step 3: points to **Memories** in the sidebar.

**Report:** the three answers, and the card as saved on the **Memories** screen.

## 6. Using a memory

1. New chat, Memory on. Ask something that needs the memory from case 5 ("What should Emma avoid at a party?").
2. Ask something unrelated ("What's a good soup recipe?").
3. Delete the memory on the Memories screen; ask the first question again.

**Expected:** 1 uses the memory (**Used N memories** under the answer); 2 doesn't need it; 3 no longer knows it.

**Report:** the answers and the "Used memories" lines.

## 7. Export: today, folded messages, private details check

1. Use the test chat (with a Start fresh in the middle). Click **Export…** on the chat.
2. Check the screen: the chat is ticked, **From** is today, **Only what the chats show** and **Check for private
   details first** are ticked.
3. **Check and download**; review the list; untick one item; download.
4. Open the file in Notepad. Repeat with **Only what the chats show** unticked, and once as JSON.

**Expected:** the list has names, health details, doctor and clinic, dates away, codes, phone numbers, and doesn't
list Hearthvault's own words, model names, speeds, or today's date and time zone; every ticked detail is
**[removed]** everywhere in the file (also in the thinking, the title and other spellings like "December 20-27");
the unticked one stays; folded messages are in the file only when that box is unticked.

**Report:** the file, a screenshot of the list, and anything private left in or harmless removed.

## 8. Attachments: documents and pictures

1. Attach a text PDF, a scanned PDF, a Word file, an Excel file, and paste a screenshot (Ctrl+V).
2. Ask a question about each (one that needs something deep inside a long document too).

**Expected:** text files are read and answered from; the scanned PDF is attached as "scan · N pages, read as
pictures" with one picture per page (up to 6), a model that reads pictures reads it and its answer has the "check
them against the original" note (a black-and-white office scan in fax format works too; only JBIG2 and JPEG 2000
scans are refused, naming the format); a picture works
with a model that reads pictures, and is refused (with a reason) by one that doesn't; a document too long for the
model gets the "filled the context" note.

**Report:** each file type and the result.

## 9. Web search

1. Turn **Web: on**; ask something current ("What's the weather in Willis this weekend?" or a recent news item).
2. **Deny** the first request; ask again and **Allow**; on a page card use **Always allow <site>**.
3. Close the tab while a request waits; reopen.
4. **Settings → Outbound requests**.

**Expected:** nothing is sent before Allow; a denied search is handled gracefully; the answer cites sources; the
trusted site is read without asking next time; closing the tab denies the waiting request; every request is in the
log.

**Report:** the answers and the log lines.

## 10. Thinking off, Stop, Regenerate

1. Set **Thinking: off**; ask something. 2. Ask a long question and click **Stop** partway. 3. **Regenerate**.

**Expected:** no thinking shown with it off (or a note if the model can't turn it off); the stopped answer is kept
as "stopped before the end"; Regenerate replaces the last answer.

**Report:** anything that errors or looks wrong.

## 11. Home hub: joining and removing a device

1. On the hub: **Settings → Home hub** on. On BEELINKY-01: open the hub's address, **Ask to join**; approve at the hub
   when the numbers match.
2. On BEELINKY: chat, open Memories, try Settings (hidden).
3. Restart Hearthvault on the hub while BEELINKY's page is open.
4. Remove BEELINKY at the hub.

**Expected:** joins with matching numbers; BEELINKY chats with the hub's models and memories and can't reach
Settings; the page recovers after the restart; once removed, BEELINKY sees the join page again.

**Report:** each step's result.

**Also (hub availability):** restart the hub PC and, before signing in, try the hub's address from BEELINKY.
**Expected today:** it can't be reached until someone signs in, starts Hearthvault and Ollama runs; Help → Home hub →
**Keeping the hub available** explains this and how to stop the hub sleeping. Report anything it doesn't cover.

## 12. PC link

1. On the laptop's own Hearthvault: **Settings → Link to a home hub** → **Find hubs on my network** → **Ask to join**
   → approve at the hub.
2. **Send this PC's details to the hub**; check the hub's Memories.
3. **Unlink**.

**Expected:** the hub lists the laptop as a PC; its hardware/role/drives memories appear on the hub; unlinking
removes the link on both sides.

**Report:** each step's result.

## 13. Failures: Ollama stopped, model too big

1. Quit Ollama (tray icon) and ask a question; start Ollama and ask again.
2. Pick a model larger than the graphics card (if you have one) and ask.

**Expected:** a clear message saying Ollama isn't reachable, and it works again once Ollama is back; the big model
works but slowly, with the GPU share shown under the answer.

**Report:** the messages shown.

## 14. Install, update, restart

1. Run the installer on a PC that has Hearthvault (update) and, if possible, on one that doesn't.
2. Restart the PC; start from the shortcut.

**Expected:** the installer finishes without errors and lists no missing files; chats, memories and settings
survive; README.md is in the install folder (chats asked about the app read it, with Help).

**Report:** the installer's output if anything is red.

## 15. Website and community pages

1. Open https://hearthvault.org (and www.); click every link; use both **Copy** buttons.
2. Open Discussions → New discussion in **Prompts** and **Models and hardware**; open a new Issue.

**Expected:** https with no warning; Copy says "Copied"; links work; the forms appear with the privacy box.

**Report:** anything broken.

## 16. Fresh eyes

Give the laptop to someone else in the house with no instructions: "Ask it something you'd normally search for."
Watch without helping.

**Report:** where they hesitated or got stuck, in their words.

---

## How to report a result

For each case, send:

- the case number and **pass** or what was unexpected,
- the model and the PC it ran on,
- screenshots or an export (with the private details check on) of anything unexpected,
- for errors: the message on the page and the last lines of the Hearthvault window.

Update the **Last result** column above when a case passes (date and version), so the next round starts where this
one ended.
