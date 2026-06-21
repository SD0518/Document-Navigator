# Quick Testing Checklist

Run these tests to verify the slider integration works correctly:

## ✅ Pre-Test Setup

- [ ] Ensure you have at least 1-2 PDFs in `data/pdfs/`
- [ ] Vector database is built (`vectorstore/` folder exists)
- [ ] Streamlit app starts without errors
- [ ] All sliders appear in the sidebar

---

## ✅ Test 1: Top-K Results (No Rebuild)

### Action:

1. Set Top-K slider to **3**
2. Ask a question: "What is a Star Schema?"
3. Check the **Retrieval Trace** table
4. Check the **Retrieved Chunks** section
5. Count the rows

### Expected Result:

- ✅ Retrieval Trace shows **exactly 3 rows**
- ✅ Retrieved Chunks shows **exactly 3 expandable cards**
- ✅ Metrics card shows "Documents: 3"
- ✅ **No rebuild button appears**
- ✅ Response generated successfully

### Action 2:

1. Change Top-K slider to **8**
2. Ask a different question: "What is Data Preprocessing?"
3. Check the Retrieval Trace again

### Expected Result:

- ✅ Retrieval Trace shows **exactly 8 rows**
- ✅ Retrieved Chunks shows **exactly 8 expandable cards**
- ✅ Metrics card shows "Documents: 8"
- ✅ **No rebuild needed**

---

## ✅ Test 2: Chunk Size Change (Requires Rebuild)

### Action:

1. Current Chunk Size slider at **500**
2. Move Chunk Size slider to **600**
3. Observe the sidebar

### Expected Result:

- ✅ Yellow warning appears: "⚠️ Chunk settings changed"
- ✅ Warning shows new values: "Chunk Size: 600"
- ✅ "🔄 Rebuild Vector Database" button appears

### Action 2:

1. Click "🔄 Rebuild Vector Database" button
2. Wait for rebuild to complete

### Expected Result:

- ✅ Blue info box appears: "🔄 Rebuilding vector database..."
- ✅ Spinner shows "Processing documents..."
- ✅ Success message: "✨ Vector database rebuilt successfully!"
- ✅ Info box shows PDF count

### Action 3:

1. Ask a question
2. Check Retrieval Trace

### Expected Result:

- ✅ Query works normally
- ✅ Retrieved chunks are created with new chunk_size=600
- ✅ Chunk previews in "Retrieved Chunks" appear with new size

---

## ✅ Test 3: Chunk Overlap Change (Requires Rebuild)

### Action:

1. Current Chunk Overlap slider at **100**
2. Move Chunk Overlap slider to **50**
3. Observe the sidebar

### Expected Result:

- ✅ Yellow warning appears: "⚠️ Chunk settings changed"
- ✅ Warning shows new values: "Chunk Overlap: 50"
- ✅ "🔄 Rebuild Vector Database" button appears

### Action 2:

1. Click "🔄 Rebuild Vector Database" button
2. Wait for rebuild

### Expected Result:

- ✅ Rebuild succeeds
- ✅ Success message appears
- ✅ Warning disappears
- ✅ Normal UI state restored

---

## ✅ Test 4: Multiple Settings Changes

### Action:

1. Change Chunk Size to **400**
2. Change Chunk Overlap to **75**
3. Observe sidebar

### Expected Result:

- ✅ Single warning appears (not two separate ones)
- ✅ Shows both changed values
- ✅ Rebuild button still appears once

### Action 2:

1. Click rebuild
2. Wait for completion

### Expected Result:

- ✅ Rebuild uses both new values
- ✅ Success message appears
- ✅ Both settings saved

---

## ✅ Test 5: Top-K During Rebuild

### Action:

1. Start rebuilding with new Chunk Size
2. While rebuild is running, move Top-K slider from 5 to 10

### Expected Result:

- ✅ Top-K slider updates in real-time
- ✅ No errors occur
- ✅ Rebuild completes successfully

### Action 3:

1. Ask a query after rebuild finishes

### Expected Result:

- ✅ Query retrieves 10 documents (Top-K=10)
- ✅ Documents use new chunk size
- ✅ Everything works correctly

---

## ✅ Test 6: PDF Upload with Custom Settings

### Action:

1. Set Chunk Size to **600**
2. Set Chunk Overlap to **120**
3. Upload 1 new PDF
4. Click "🔄 Process PDFs"

### Expected Result:

- ✅ File saved message appears
- ✅ Blue "🔄 Rebuilding vector database..." appears
- ✅ Spinner shows processing
- ✅ Success: "✨ X PDF(s) indexed successfully!"
- ✅ PDF count updated
- ✅ New PDF is indexed with chunk_size=600, chunk_overlap=120

### Action 2:

1. Ask a question about the new PDF

### Expected Result:

- ✅ Query retrieves relevant chunks from new PDF
- ✅ Retrieved chunks use the new chunk settings
- ✅ Citations show the new PDF filename

---

## ✅ Test 7: Session State Persistence

### Action:

1. Set Top-K to 7
2. Set Chunk Size to 550
3. Set Chunk Overlap to 110
4. Press F5 or refresh the browser

### Expected Result:

- ✅ After refresh, Top-K slider still shows **7**
- ✅ Chunk Size slider still shows **550**
- ✅ Chunk Overlap slider still shows **110**
- ✅ Settings persisted across reruns

---

## ✅ Test 8: Edge Cases

### Action 1: Minimum Values

1. Set Top-K to **1**
2. Ask a question

### Expected Result:

- ✅ Only 1 chunk retrieved
- ✅ Metrics show "Documents: 1"
- ✅ No errors

### Action 2: Maximum Values

1. Set Top-K to **15**
2. Set Chunk Size to **1000**
3. Set Chunk Overlap to **200**
4. Rebuild
5. Ask a question

### Expected Result:

- ✅ Rebuild completes
- ✅ Query retrieves up to 15 chunks (or fewer if not enough docs)
- ✅ Large chunks loaded correctly
- ✅ No errors

---

## ✅ Pass/Fail Summary

| Test                          | Pass | Fail | Notes |
| ----------------------------- | ---- | ---- | ----- |
| Test 1: Top-K Works           | ☐    | ☐    |       |
| Test 2: Chunk Size Rebuild    | ☐    | ☐    |       |
| Test 3: Chunk Overlap Rebuild | ☐    | ☐    |       |
| Test 4: Multiple Changes      | ☐    | ☐    |       |
| Test 5: Top-K During Rebuild  | ☐    | ☐    |       |
| Test 6: PDF Upload            | ☐    | ☐    |       |
| Test 7: Session Persistence   | ☐    | ☐    |       |
| Test 8: Edge Cases            | ☐    | ☐    |       |

---

## Common Issues & Solutions

### Issue: "Vector database not found"

**Solution:** Run `python ingest.py` to create initial database

### Issue: Rebuild times out

**Solution:** Check for corrupted PDFs, reduce number of PDFs, or increase timeout

### Issue: Top-K changes not working

**Solution:** Make sure you're asking a NEW question after changing Top-K

### Issue: Slider values reset after refresh

**Solution:** Check browser cache, clear cache if needed

### Issue: Rebuild fails with "Process timed out"

**Solution:** Large PDFs can take time. Increase timeout in `run_ingest_process()`
