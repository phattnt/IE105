# Ví dụ kiểm tra thủ công D0 (PrimeVul test, seed 0, W=31)

Ký hiệu trong lát cắt trên `func_f`: `+` = dòng thuộc chỗ sửa, `*` = dòng neo xuất phát, ` ` = dòng phụ thuộc dữ liệu/điều khiển hoặc chữ ký hàm.

## A. Cửa sổ hụt phép kiểm nhưng lát cắt ngược giữ được (tổng 7 cặp)

### idx_v=217551 (elfspirit) | kind=add_only | hunks=2 | span=653 | guard_dist=74 | slice_covers_patch=True

```diff
--- 
+++ 
@@ -182,4 +182,8 @@
         for (int i = 0; i < ehdr->e_shnum; i++) {
             name = elf_map + shstrtab.sh_offset + shdr[i].sh_name;
+            if (validated_offset(name, elf_map, elf_map + st.st_size)) {
+                ERROR("Corrupt file format\n");
+                return -1;
+            }
 
             switch (shdr[i].sh_type) {
@@ -828,4 +832,8 @@
         for (int i = 0; i < ehdr->e_shnum; i++) {
             name = elf_map + shstrtab.sh_offset + shdr[i].sh_name;
+            if (validated_offset(name, elf_map, elf_map + st.st_size)) {
+                ERROR("Corrupt file format\n");
+                return -1;
+            }
 
             switch (shdr[i].sh_type) {
```

Lát cắt ngược trên `func_f` từ dòng `257`:

```c
    0 | int parse(char *elf) {
    1 |     int fd;
    2 |     struct stat st;
    3 |     uint8_t *elf_map;
    6 |     char *name;
   11 |     fd = open(elf, O_RDONLY);
   12 |     if (fd < 0) {
   14 |         return -1;
   17 |     if (fstat(fd, &st) < 0) {
   19 |         return -1;
   22 |     elf_map = mmap(0, st.st_size, PROT_READ | PROT_WRITE, MAP_PRIVATE, fd, 0);
   23 |     if (elf_map == MAP_FAILED) {
   25 |         return -1;
   29 |     if (MODE == ELFCLASS32) {
   31 |         Elf32_Ehdr *ehdr;
   32 |         ehdr = (Elf32_Ehdr *)elf_map;
  171 |         Elf32_Shdr *shdr;
  172 |         Elf32_Phdr *phdr;
  173 |         Elf32_Shdr shstrtab;
  175 |         shdr = (Elf32_Shdr *)&elf_map[ehdr->e_shoff];
  176 |         phdr = (Elf32_Phdr *)&elf_map[ehdr->e_phoff];
  177 |         shstrtab = shdr[ehdr->e_shstrndx];
  181 |         for (int i = 0; i < ehdr->e_shnum; i++) {
  182 |             name = elf_map + shstrtab.sh_offset + shdr[i].sh_name;
+ 183 |             if (validated_offset(name, elf_map, elf_map + st.st_size)) {
+ 185 |                 return -1;
* 257 |             if (strlen(name) > 15) {
```

### idx_v=204351 (squirrel) | kind=add_only | hunks=1 | span=2 | guard_dist=24 | slice_covers_patch=True

```diff
--- 
+++ 
@@ -10,4 +10,7 @@
         return true;
     }
+	if (_members->CountUsed() >= MEMBER_MAX_COUNT) {
+		return false;
+	}
     if(belongs_to_static_table) {
         SQInteger mmidx;
```

Lát cắt ngược trên `func_f` từ dòng `35`:

```c
    0 | bool SQClass::NewSlot(SQSharedState *ss,const SQObjectPtr &key,const SQObjectPtr &val,bool bstatic)
    2 |     SQObjectPtr temp;
    3 |     bool belongs_to_static_table = sq_type(val) == OT_CLOSURE || sq_type(val) == OT_NATIVECLOSURE || bstatic;
    6 |     if(_members->Get(key,temp) && _isfield(temp)) //overrides the default value
    8 |         _defaultvalues[_member_idx(temp)].val = val;
+  11 | 	if (_members->CountUsed() >= MEMBER_MAX_COUNT) {
+  12 | 		return false;
   14 |     if(belongs_to_static_table) {
   20 |         else {
   21 |             SQObjectPtr theval = val;
   22 |             if(_base && sq_type(val) == OT_CLOSURE) {
   23 |                 theval = _closure(val)->Clone();
   24 |                 _closure(theval)->_base = _base;
   27 |             if(sq_type(temp) == OT_NULL) {
*  35 |                 _members->NewSlot(key,SQObjectPtr(_make_method_idx(_methods.size())));
```

### idx_v=216513 (openssl) | kind=mixed | hunks=2 | span=177 | guard_dist=172 | slice_covers_patch=True

```diff
--- 
+++ 
@@ -29,4 +29,10 @@
     switch (i) {
     case NID_pkcs7_signed:
+        /*
+         * p7->d.sign->contents is a PKCS7 structure consisting of a contentType
+         * field and optional content.
+         * data_body is NULL if that structure has no (=detached) content
+         * or if the contentType is wrong (i.e., not "data").
+         */
         data_body = PKCS7_get_octet_string(p7->d.sign->contents);
         md_sk = p7->d.sign->md_algs;
@@ -35,4 +41,5 @@
         rsk = p7->d.signed_and_enveloped->recipientinfo;
         md_sk = p7->d.signed_and_enveloped->md_algs;
+        /* data_body is NULL if the optional EncryptedContent is missing. */
         data_body = p7->d.signed_and_enveloped->enc_data->enc_data;
         enc_alg = p7->d.signed_and_enveloped->enc_data->algorithm;
@@ -47,4 +54,5 @@
         rsk = p7->d.enveloped->recipientinfo;
         enc_alg = p7->d.enveloped->enc_data->algorithm;
+        /* data_body is NULL if the optional EncryptedContent is missing. */
         data_body = p7->d.enveloped->enc_data->enc_data;
         evp_cipher = EVP_get_cipherbyobj(enc_alg->algorithm);
@@ -57,4 +65,10 @@
     default:
         PKCS7err(PKCS7_F_PKCS7_DATADECODE, PKCS7_R_UNSUPPORTED_CONTENT_TYPE);
+        goto err;
+    }
+
+    /* Detached content must be supplied via in_bio instead. */
+    if (data_body == NULL && in_bio == NULL) {
+        PKCS7err(PKCS7_F_PKCS7_DATADECODE, PKCS7_R_NO_CONTENT);
         goto err;
     }
@@ -227,5 +241,5 @@
     }
 #if 1
-    if (PKCS7_is_detached(p7) || (in_bio != NULL)) {
+    if (in_bio != NULL) {
         bio = in_bio;
     } else {
```

Lát cắt ngược trên `func_f` từ dòng `242`:

```c
    0 | BIO *PKCS7_dataDecode(PKCS7 *p7, EVP_PKEY *pkey, BIO *in_bio, X509 *pcert)
   11 |     STACK_OF(X509_ALGOR) *md_sk = NULL;
   15 |     if (p7 == NULL) {
   17 |         return NULL;
   20 |     if (p7->d.ptr == NULL) {
   22 |         return NULL;
   25 |     i = OBJ_obj2nid(p7->type);
   26 |     p7->state = PKCS7_S_HEADER;
   37 |         md_sk = p7->d.sign->md_algs;
   41 |         md_sk = p7->d.signed_and_enveloped->md_algs;
+  70 |     if (data_body == NULL && in_bio == NULL) {
   72 |         goto err;
   76 |     if (md_sk != NULL) {
   77 |         for (i = 0; i < sk_X509_ALGOR_num(md_sk); i++) {
+ 242 |     if (in_bio != NULL) {
```

### idx_v=195551 (hhvm) | kind=mixed | hunks=5 | span=53 | guard_dist=28 | slice_covers_patch=True

```diff
--- 
+++ 
@@ -1,10 +1,29 @@
-bool WddxPacket::recursiveAddVar(const String& varName,
-                                 const Variant& varVariant,
-                                 bool hasVarTag) {
-
+bool WddxPacket::recursiveAddVarImpl(const String& varName,
+                                     const Variant& varVariant,
+                                     bool hasVarTag,
+                                     SeenContainers& seen) {
   bool isArray = varVariant.isArray();
   bool isObject = varVariant.isObject();
 
   if (isArray || isObject) {
+    Array varAsArray;
+    Object varAsObject;
+    ArrayOrObject ptr;
+    if (isArray) {
+      varAsArray = varVariant.toArray();
+      ptr = varAsArray.get();
+    }
+    if (isObject) {
+      varAsObject = varVariant.toObject();
+      varAsArray = varAsObject.toArray();
+      ptr = varAsObject.get();
+    }
+    assert(!ptr.isNull());
+    if (!seen.emplace(ptr).second) {
+      raise_warning("recursion detected");
+      return false;
+    }
+    SCOPE_EXIT { seen.erase(ptr); };
+
     if (hasVarTag) {
       m_packetString.append("<var name='");
@@ -12,9 +31,4 @@
       m_packetString.append("'>");
     }
-
-    Array varAsArray;
-    Object varAsObject = varVariant.toObject();
-    if (isArray) varAsArray = varVariant.toArray();
-    if (isObject) varAsArray = varAsObject.toArray();
 
     int length = varAsArray.length();
@@ -35,7 +49,7 @@
       }
       for (ArrayIter it(varAsArray); it; ++it) {
-        Variant key = it.first();
-        Variant value = it.second();
-        recursiveAddVar(key.toString(), value, isObject);
+        auto key = it.first();
+        auto const& value = it.secondRef();
+        recursiveAddVarImpl(key.toString(), value, isObject, seen);
       }
       if (isObject) {
```

Lát cắt ngược trên `func_f` từ dòng `39`:

```c
+   0 | bool WddxPacket::recursiveAddVarImpl(const String& varName,
    1 |                                      const Variant& varVariant,
+   2 |                                      bool hasVarTag,
+   3 |                                      SeenContainers& seen) {
    4 |   bool isArray = varVariant.isArray();
    5 |   bool isObject = varVariant.isObject();
    7 |   if (isArray || isObject) {
+   8 |     Array varAsArray;
+   9 |     Object varAsObject;
+  11 |     if (isArray) {
+  12 |       varAsArray = varVariant.toArray();
+  15 |     if (isObject) {
+  16 |       varAsObject = varVariant.toObject();
+  17 |       varAsArray = varAsObject.toArray();
   33 |     int length = varAsArray.length();
   34 |     if (length > 0) {
   37 |       if (isObject) {
*  39 |         if (!isArray) {
```

### idx_v=195742 (gpac) | kind=add_only | hunks=1 | span=1 | guard_dist=16 | slice_covers_patch=True

```diff
--- 
+++ 
@@ -31,5 +31,6 @@
 
 		if (e >= 0) {
-
+			//safety check, should never happen
+			if (!a) return GF_ISOM_INVALID_FILE;
 		} else if (e == GF_ISOM_INCOMPLETE_FILE) {
 			/*our mdat is uncomplete, only valid for READ ONLY files...*/
```

Lát cắt ngược trên `func_f` từ dòng `49`:

```c
    0 | static GF_Err gf_isom_parse_movie_boxes_internal(GF_ISOFile *mov, u32 *boxType, u64 *bytesMissing, Bool progressive_mode)
    2 | 	GF_Box *a;
    4 | 	GF_Err e = GF_OK;
    7 | 	if (mov->single_moof_mode && mov->single_moof_state == 2) {
    8 | 		return e;
   22 | 	while (gf_bs_available(mov->movieFileMap->bs)) {
   23 | 		*bytesMissing = 0;
   25 | 		mov->current_top_box_start = gf_bs_get_position(mov->movieFileMap->bs) + mov->bytes_removed;
   29 | 		e = gf_isom_parse_root_box(&a, mov->movieFileMap->bs, boxType, bytesMissing, progressive_mode);
   31 | 		if (e >= 0) {
+  33 | 			if (!a) return GF_ISOM_INVALID_FILE;
*  49 | 		switch (a->type) {
```

## B. Cả cửa sổ lẫn lát cắt ngược đều hụt phép kiểm (tổng 14 cặp)

### idx_v=208912 (vim) | kind=mixed | hunks=4 | span=962 | guard_dist=510 | slice_covers_patch=True

```diff
--- 
+++ 
@@ -31,4 +31,5 @@
     expand_T	xpc;
     long	*b_im_ptr = NULL;
+    buf_T	*b_im_ptr_buf = NULL;	// buffer where b_im_ptr is valid
     cmdline_info_T save_ccline;
     int		did_save_ccline = FALSE;
@@ -127,4 +128,5 @@
 	else
 	    b_im_ptr = &curbuf->b_p_imsearch;
+	b_im_ptr_buf = curbuf;
 	if (*b_im_ptr == B_IMODE_LMAP)
 	    State |= MODE_LANGMAP;
@@ -478,5 +480,6 @@
 
 	case Ctrl_HAT:
-		cmdline_toggle_langmap(b_im_ptr);
+		cmdline_toggle_langmap(
+				    buf_valid(b_im_ptr_buf) ? b_im_ptr : NULL);
 		goto cmdline_not_changed;
 
@@ -988,5 +991,6 @@
 
 #ifdef HAVE_INPUT_METHOD
-    if (b_im_ptr != NULL && *b_im_ptr != B_IMODE_LMAP)
+    if (b_im_ptr != NULL && buf_valid(b_im_ptr_buf)
+						  && *b_im_ptr != B_IMODE_LMAP)
 	im_save_status(b_im_ptr);
     im_set_active(FALSE);
```

Lát cắt ngược trên `func_f` từ dòng `992`:

```c
    0 | getcmdline_int(
    1 |     int		firstc,
    2 |     long	count UNUSED,	// only used for incremental search
    3 |     int		indent,		// indent for inside conditionals
    4 |     int		clear_ccline)	// clear ccline first
    8 |     int		i;
   31 |     long	*b_im_ptr = NULL;
+  32 |     buf_T	*b_im_ptr_buf = NULL;	// buffer where b_im_ptr is valid
   90 |     if (!cmd_silent)
   92 | 	i = msg_scrolled;
   93 | 	msg_scrolled = 0;		// avoid wait_return() message
   95 | 	msg_scrolled += i;
  126 | 	    b_im_ptr = &curbuf->b_p_iminsert;
  128 | 	    b_im_ptr = &curbuf->b_p_imsearch;
+ 129 | 	b_im_ptr_buf = curbuf;
+ 992 |     if (b_im_ptr != NULL && buf_valid(b_im_ptr_buf)
+ 993 | 						  && *b_im_ptr != B_IMODE_LMAP)
```

### idx_v=197805 (curl) | kind=add_only | hunks=1 | span=5 | guard_dist=17 | slice_covers_patch=False

```diff
--- 
+++ 
@@ -139,4 +139,9 @@
           done = TRUE;
           if(!co->name || !co->value) {
+            badcookie = TRUE;
+            break;
+          }
+          if(invalid_octets(whatptr) || invalid_octets(name)) {
+            infof(data, "invalid octets in name/value, cookie dropped");
             badcookie = TRUE;
             break;
```

Lát cắt ngược trên `func_f` từ dòng `160`:

```c
    0 | Curl_cookie_add(struct Curl_easy *data,
    6 |                 struct CookieInfo *c,
    7 |                 bool httpheader, /* TRUE if HTTP header-style line */
    8 |                 bool noexpire, /* if TRUE, skip remove_expired() */
    9 |                 char *lineptr,   /* first character of the line */
   10 |                 const char *domain, /* default domain */
   11 |                 const char *path,   /* full path used when this cookie is set,
   14 |                 bool secure)  /* TRUE if connection is over secure origin */
   39 |   if(httpheader) {
   41 |     char name[MAX_NAME];
   42 |     char what[MAX_NAME];
   59 |     do {
   61 |       name[0] = what[0] = 0; /* init the buffers */
   64 |                      name, what)) {
   73 |         size_t len = strlen(what);
   82 |         if(nlen >= (MAX_NAME-1) || len >= (MAX_NAME-1) ||
   83 |            ((nlen + len) > MAX_NAME)) {
   87 |           return NULL;
  106 |         while(len && ISBLANK(what[len-1])) {
  107 |           what[len-1] = 0;
  108 |           len--;
  149 |         else if(!len) {
* 160 |           if(strcasecompare("secure", name)) {
```

### idx_v=197095 (tensorflow) | kind=modify_replace_only | hunks=1 | span=1 | guard_dist=16 | slice_covers_patch=False

```diff
--- 
+++ 
@@ -64,5 +64,5 @@
       input2_data_reset = input2_data_ptr;
     }
-  } else {
+  } else if (input1_data_ptr != nullptr) {
     // Special case of y4 == 1, in which the innermost loop is a single
     // element and can be combined with the next (y3) as an inner broadcast.
```

Lát cắt ngược trên `func_f` từ dòng `81`:

```c
    0 | inline void BinaryBroadcastFiveFold(const ArithmeticParams& unswitched_params,
    1 |                                     const RuntimeShape& unswitched_input1_shape,
    2 |                                     const T* unswitched_input1_data,
    3 |                                     const RuntimeShape& unswitched_input2_shape,
    4 |                                     const T* unswitched_input2_data,
    5 |                                     const RuntimeShape& output_shape,
    6 |                                     T* output_data, ElementwiseF elementwise_f,
    7 |                                     ScalarBroadcastF scalar_broadcast_f) {
    8 |   ArithmeticParams switched_params = unswitched_params;
    9 |   switched_params.input1_offset = unswitched_params.input2_offset;
   10 |   switched_params.input1_multiplier = unswitched_params.input2_multiplier;
   11 |   switched_params.input1_shift = unswitched_params.input2_shift;
   12 |   switched_params.input2_offset = unswitched_params.input1_offset;
   13 |   switched_params.input2_multiplier = unswitched_params.input1_multiplier;
   14 |   switched_params.input2_shift = unswitched_params.input1_shift;
   20 |   const ArithmeticParams& params =
   22 |   const T* input1_data =
   24 |   const T* input2_data =
   31 |   T* output_data_ptr = output_data;
   32 |   const T* input1_data_ptr = input1_data;
   33 |   const T* input2_data_reset = input2_data;
   39 |   int y0 = params.broadcast_shape[0];
   40 |   int y1 = params.broadcast_shape[1];
   41 |   int y2 = params.broadcast_shape[2];
   42 |   int y3 = params.broadcast_shape[3];
   43 |   int y4 = params.broadcast_shape[4];
   44 |   if (y4 > 1) {
   47 |     for (int i0 = 0; i0 < y0; ++i0) {
   48 |       const T* input2_data_ptr = nullptr;
 
```

### idx_v=196322 (linux) | kind=add_only | hunks=2 | span=6 | guard_dist=24 | slice_covers_patch=False

```diff
--- 
+++ 
@@ -60,7 +60,13 @@
 	case PTR_TO_BUF | MEM_RDONLY:
 	case PTR_TO_STACK:
+		/* Some of the argument types nevertheless require a
+		 * zero register offset.
+		 */
+		if (arg_type == ARG_PTR_TO_ALLOC_MEM)
+			goto force_off_check;
 		break;
 	/* All the rest must be rejected: */
 	default:
+force_off_check:
 		err = __check_ptr_off_reg(env, reg, regno,
 					  type == PTR_TO_BTF_ID);
```

Lát cắt ngược trên `func_f` từ dòng `88`:

```c
    0 | static int check_func_arg(struct bpf_verifier_env *env, u32 arg,
    1 | 			  struct bpf_call_arg_meta *meta,
    2 | 			  const struct bpf_func_proto *fn)
    4 | 	u32 regno = BPF_REG_1 + arg;
    6 | 	enum bpf_arg_type arg_type = fn->arg_type[arg];
    7 | 	enum bpf_reg_type type = reg->type;
    8 | 	int err = 0;
   13 | 	err = check_reg_arg(env, regno, SRC_OP);
   17 | 	if (arg_type == ARG_ANYTHING) {
   21 | 			return -EACCES;
   26 | 	if (type_is_pkt_pointer(type) &&
   27 | 	    !may_access_direct_pkt_data(env, meta, BPF_READ)) {
   29 | 		return -EACCES;
   32 | 	if (base_type(arg_type) == ARG_PTR_TO_MAP_VALUE ||
   33 | 	    base_type(arg_type) == ARG_PTR_TO_UNINIT_MAP_VALUE) {
   34 | 		err = resolve_map_arg_type(env, meta, &arg_type);
   36 | 			return err;
   45 | 	err = check_reg_type(env, regno, arg_type, fn->arg_btf_id[arg]);
   70 | 		err = __check_ptr_off_reg(env, reg, regno,
   71 | 					  type == PTR_TO_BTF_ID);
   85 | 		meta->ref_obj_id = reg->ref_obj_id;
*  88 | 	if (arg_type == ARG_CONST_MAP_PTR) {
```

### idx_v=212433 (vim) | kind=add_only | hunks=1 | span=5 | guard_dist=89 | slice_covers_patch=False

```diff
--- 
+++ 
@@ -440,4 +440,14 @@
 					  // found: all matches found.
 
+	    // A tag function may do anything, which may cause various
+	    // information to become invalid.  At least check for the tagstack
+	    // to still be the same.
+	    if (tagstack != curwin->w_tagstack)
+	    {
+		emsg(_(e_window_unexpectedly_close_while_searching_for_tags));
+		FreeWild(new_num_matches, new_matches);
+		break;
+	    }
+
 	    // If there already were some matches for the same name, move them
 	    // to the start.  Avoids that the order changes when using
```

Lát cắt ngược trên `func_f` từ dòng `533`:

```c
    0 | do_tag(
    1 |     char_u	*tag,		// tag (pattern) to jump to
    2 |     int		type,
    3 |     int		count,
    4 |     int		forceit,	// :ta with !
    5 |     int		verbose)	// print "tag not found" message
    7 |     taggy_T	*tagstack = curwin->w_tagstack;
    8 |     int		tagstackidx = curwin->w_tagstackidx;
   16 |     int		i;
   21 |     fmark_T	saved_fmark;
   25 |     int		new_num_matches;
   27 |     int		use_tagstack;
   35 |     static int		num_matches = 0;
   56 | 	num_matches = 0;
   72 |     CLEAR_POS(&saved_fmark.mark);	// shutup gcc 4.0
   73 |     saved_fmark.fnum = 0;
   78 |     if ((!p_tgst && *tag != NUL))
   80 | 	use_tagstack = FALSE;
   95 | 	    use_tagstack = FALSE;
   98 | 	    use_tagstack = TRUE;
  373 |     for (;;)
  396 | 		|| (cur_match >= num_matches && max_num_matches != MAXCOL)
  412 | 		max_num_matches = MAXCOL;
  414 | 		max_num_matches = cur_match + 1;
  437 | 		    && new_num_matches < max_num_matches)
  438 | 		max_num_matches = MAXCOL; // If less than max_num_matches
  480 | 	    num_matches = new_num_matches;
  492 | 	else
  494 | 	    int ask_for_selection = FALSE;
  497 | 	    if (type == DT_CSCOPE && num_matches > 1)
  500 | 		ask_for_selection = TRUE;
  508 | 	    else if (type == DT_SELECT || (type == DT_JUMP && num_matches > 1))
  511 | 		ask_for_selection = TRUE;
  522 | 	    if (ask_for_selection == TRUE)
  527 | 		i = prompt_for_number(NULL);
  528 | 		if (i <= 0 || i > num_matches || got_int)
  531 | 		    if (use_tagstack)
* 533 | 			tagstack[tagstackidx].fmark = saved_fmark;
```

## C. Cặp hợp Z3 nội hàm hoàn toàn (both_sides_local) (tổng 57 cặp)

### idx_v=198169 (tensorflow) | kind=add_only | hunks=1 | span=1 | guard_dist=1 | slice_covers_patch=False

```diff
--- 
+++ 
@@ -2,4 +2,5 @@
                                int index) {
   TfLiteTensor* tensor = GetMutableInput(context, node, index);
+  if (tensor == nullptr) return nullptr;
   return tensor->is_variable ? tensor : nullptr;
 }
```

Lát cắt ngược trên `func_f` từ dòng `4`:

```c
    0 | TfLiteTensor* GetVariableInput(TfLiteContext* context, const TfLiteNode* node,
    1 |                                int index) {
    2 |   TfLiteTensor* tensor = GetMutableInput(context, node, index);
+   3 |   if (tensor == nullptr) return nullptr;
*   4 |   return tensor->is_variable ? tensor : nullptr;
```

### idx_v=206555 (php-src) | kind=modify_replace_only | hunks=1 | span=1 | guard_dist=3 | slice_covers_patch=False

```diff
--- 
+++ 
@@ -12,5 +12,5 @@
 		rlen = len;
 	} else {
-		if (remain == 0) {
+		if (remain <= 0) {
 			return EOF;
 		}
```

Lát cắt ngược trên `func_f` từ dòng `16`:

```c
    0 | static int dynamicGetbuf (gdIOCtxPtr ctx, void *buf, int len)
    3 | 	dpIOCtxPtr dctx;
    4 | 	dynamicPtr *dp;
    6 | 	dctx = (dpIOCtxPtr) ctx;
    7 | 	dp = dctx->dp;
    9 | 	remain = dp->logicalSize - dp->pos;
   10 | 	if (remain >= len) {
   11 | 		rlen = len;
+  13 | 		if (remain <= 0) {
   14 | 			return EOF;
*  16 | 		rlen = remain;
```

### idx_v=197010 (glibc) | kind=mixed | hunks=2 | span=8 | guard_dist=3 | slice_covers_patch=True

```diff
--- 
+++ 
@@ -204,6 +204,14 @@
 error:
   *dest++ = '\0';
-  if (resolved != NULL && dest - rname <= get_path_max ())
-    rname = strcpy (resolved, rname);
+  if (resolved != NULL)
+    {
+      if (dest - rname <= get_path_max ())
+	rname = strcpy (resolved, rname);
+      else
+	{
+	  failed = true;
+	  __set_errno (ENAMETOOLONG);
+	}
+    }
 
 error_nomem:
```

Lát cắt ngược trên `func_f` từ dòng `208`:

```c
    0 | realpath_stk (const char *name, char *resolved,
    1 |               struct scratch_buffer *rname_buf)
    3 |   char *dest;
   30 |   char *rname_on_stack = rname_buf->data;
   31 |   char *rname = rname_on_stack;
   37 |   idx_t prefix_len = FILE_SYSTEM_PREFIX_LEN (name);
   52 |       dest = __rawmemchr (rname, '\0');
   54 |       prefix_len = FILE_SYSTEM_PREFIX_LEN (rname);
   58 |       dest = __mempcpy (rname, name, prefix_len);
   59 |       *dest++ = '/';
   82 |       idx_t startlen = end - start;
  197 |     --dest;
  200 |     dest++;
  204 |   *dest++ = '\0';
+ 205 |   if (resolved != NULL)
+ 207 |       if (dest - rname <= get_path_max ())
* 208 | 	rname = strcpy (resolved, rname);
```

### idx_v=202659 (net) | kind=mixed | hunks=9 | span=29 | guard_dist=2 | slice_covers_patch=True

```diff
--- 
+++ 
@@ -1,32 +1,34 @@
 static void ip6gre_err(struct sk_buff *skb, struct inet6_skb_parm *opt,
-		u8 type, u8 code, int offset, __be32 info)
+		       u8 type, u8 code, int offset, __be32 info)
 {
-	const struct ipv6hdr *ipv6h = (const struct ipv6hdr *)skb->data;
-	__be16 *p = (__be16 *)(skb->data + offset);
-	int grehlen = offset + 4;
+	const struct gre_base_hdr *greh;
+	const struct ipv6hdr *ipv6h;
+	int grehlen = sizeof(*greh);
 	struct ip6_tnl *t;
+	int key_off = 0;
 	__be16 flags;
+	__be32 key;
 
-	flags = p[0];
-	if (flags&(GRE_CSUM|GRE_KEY|GRE_SEQ|GRE_ROUTING|GRE_VERSION)) {
-		if (flags&(GRE_VERSION|GRE_ROUTING))
-			return;
-		if (flags&GRE_KEY) {
-			grehlen += 4;
-			if (flags&GRE_CSUM)
-				grehlen += 4;
-		}
+	if (!pskb_may_pull(skb, offset + grehlen))
+		return;
+	greh = (const struct gre_base_hdr *)(skb->data + offset);
+	flags = greh->flags;
+	if (flags & (GRE_VERSION | GRE_ROUTING))
+		return;
+	if (flags & GRE_CSUM)
+		grehlen += 4;
+	if (flags & GRE_KEY) {
+		key_off = grehlen + offset;
+		grehlen += 4;
 	}
 
-	/* If only 8 bytes returned, keyed message will be dropped here */
-	if (!pskb_may_pull(skb, grehlen))
+	if (!pskb_may_pull(skb, offset + grehlen))
 		return;
 	ipv6h = (const struct ipv6hdr *)skb->data;
-	p = (__be16 *)(skb->data + offset);
+	greh = (const struct gre_base_hdr *)(skb->data + offset);
+	key = key_off ? *(__be32 *)(skb->data + key_off) : 0;
 
 	t = ip6gre_tunnel_lookup(skb->dev, &ipv6h->daddr, &ipv6h->saddr,
-				flags & GRE_KEY ?
-				*(((__be32 *)p) + (grehlen / 4) - 1) : 0,
-				p[1]);
+				 key, greh->protocol);
 	if (!t)
 		return;
```

Lát cắt ngược trên `func_f` từ dòng `13`:

```c
    0 | static void ip6gre_err(struct sk_buff *skb, struct inet6_skb_parm *opt,
    1 | 		       u8 type, u8 code, int offset, __be32 info)
+   3 | 	const struct gre_base_hdr *greh;
+  13 | 	greh = (const struct gre_base_hdr *)(skb->data + offset);
```

### idx_v=195742 (gpac) | kind=add_only | hunks=1 | span=1 | guard_dist=16 | slice_covers_patch=True

```diff
--- 
+++ 
@@ -31,5 +31,6 @@
 
 		if (e >= 0) {
-
+			//safety check, should never happen
+			if (!a) return GF_ISOM_INVALID_FILE;
 		} else if (e == GF_ISOM_INCOMPLETE_FILE) {
 			/*our mdat is uncomplete, only valid for READ ONLY files...*/
```

Lát cắt ngược trên `func_f` từ dòng `49`:

```c
    0 | static GF_Err gf_isom_parse_movie_boxes_internal(GF_ISOFile *mov, u32 *boxType, u64 *bytesMissing, Bool progressive_mode)
    2 | 	GF_Box *a;
    4 | 	GF_Err e = GF_OK;
    7 | 	if (mov->single_moof_mode && mov->single_moof_state == 2) {
    8 | 		return e;
   22 | 	while (gf_bs_available(mov->movieFileMap->bs)) {
   23 | 		*bytesMissing = 0;
   25 | 		mov->current_top_box_start = gf_bs_get_position(mov->movieFileMap->bs) + mov->bytes_removed;
   29 | 		e = gf_isom_parse_root_box(&a, mov->movieFileMap->bs, boxType, bytesMissing, progressive_mode);
   31 | 		if (e >= 0) {
+  33 | 			if (!a) return GF_ISOM_INVALID_FILE;
*  49 | 		switch (a->type) {
```

## D. Bản vá chỉ thêm dòng (add_only): lát cắt từ sink AST (tổng 195 cặp)

### idx_v=198161 (ImageMagick) | kind=add_only | hunks=1 | span=1 | guard_dist=None | slice_covers_patch=False

```diff
--- 
+++ 
@@ -329,4 +329,5 @@
       }
     } while(z-- >= 2);
+    quantum_info=DestroyQuantumInfo(quantum_info);
 ExitLoop:
 
```

Lát cắt ngược trên `func_f` từ dòng `2`:

```c
    0 | static Image *ReadMATImage(const ImageInfo *image_info,ExceptionInfo *exception)
*   2 |   Image *image, *image2=NULL,
    3 |    *rotated_image;
```

### idx_v=196322 (linux) | kind=add_only | hunks=2 | span=6 | guard_dist=24 | slice_covers_patch=False

```diff
--- 
+++ 
@@ -60,7 +60,13 @@
 	case PTR_TO_BUF | MEM_RDONLY:
 	case PTR_TO_STACK:
+		/* Some of the argument types nevertheless require a
+		 * zero register offset.
+		 */
+		if (arg_type == ARG_PTR_TO_ALLOC_MEM)
+			goto force_off_check;
 		break;
 	/* All the rest must be rejected: */
 	default:
+force_off_check:
 		err = __check_ptr_off_reg(env, reg, regno,
 					  type == PTR_TO_BTF_ID);
```

Lát cắt ngược trên `func_f` từ dòng `88`:

```c
    0 | static int check_func_arg(struct bpf_verifier_env *env, u32 arg,
    1 | 			  struct bpf_call_arg_meta *meta,
    2 | 			  const struct bpf_func_proto *fn)
    4 | 	u32 regno = BPF_REG_1 + arg;
    6 | 	enum bpf_arg_type arg_type = fn->arg_type[arg];
    7 | 	enum bpf_reg_type type = reg->type;
    8 | 	int err = 0;
   13 | 	err = check_reg_arg(env, regno, SRC_OP);
   17 | 	if (arg_type == ARG_ANYTHING) {
   21 | 			return -EACCES;
   26 | 	if (type_is_pkt_pointer(type) &&
   27 | 	    !may_access_direct_pkt_data(env, meta, BPF_READ)) {
   29 | 		return -EACCES;
   32 | 	if (base_type(arg_type) == ARG_PTR_TO_MAP_VALUE ||
   33 | 	    base_type(arg_type) == ARG_PTR_TO_UNINIT_MAP_VALUE) {
   34 | 		err = resolve_map_arg_type(env, meta, &arg_type);
   36 | 			return err;
   45 | 	err = check_reg_type(env, regno, arg_type, fn->arg_btf_id[arg]);
   70 | 		err = __check_ptr_off_reg(env, reg, regno,
   71 | 					  type == PTR_TO_BTF_ID);
   85 | 		meta->ref_obj_id = reg->ref_obj_id;
*  88 | 	if (arg_type == ARG_CONST_MAP_PTR) {
```

### idx_v=216965 (server) | kind=add_only | hunks=1 | span=4 | guard_dist=5 | slice_covers_patch=False

```diff
--- 
+++ 
@@ -7,4 +7,9 @@
                error_if_full_join(join)))
     DBUG_RETURN(1);
+  if (join->implicit_grouping)
+  {
+    my_error(ER_INVALID_GROUP_FUNC_USE, MYF(0));
+    DBUG_RETURN(1);
+  }
   main_table=join->join_tab->table;
   table_to_update= 0;
```

Lát cắt ngược trên `func_f` từ dòng `13`:

```c
    0 | multi_update::initialize_tables(JOIN *join)
*  13 |   main_table=join->join_tab->table;
```

### idx_v=195670 (pjproject) | kind=add_only | hunks=1 | span=1 | guard_dist=None | slice_covers_patch=False

```diff
--- 
+++ 
@@ -98,4 +98,6 @@
 	while (pj_scan_strcmp(scanner, "]]>", 3)) {
 	    pj_str_t dummy;
+
+	    pj_scan_advance_n(scanner, 1, PJ_FALSE);
 	    pj_scan_get_until_ch(scanner, ']', &dummy);
 	}
```

Lát cắt ngược trên `func_f` từ dòng `49`:

```c
    0 | static pj_xml_node *xml_parse_node( pj_pool_t *pool, pj_scanner *scanner)
    2 |     pj_xml_node *node;
   43 |     node = alloc_node(pool);
*  49 |     pj_scan_get_until_chr( scanner, " />\t\r\n", &node->name);
```

### idx_v=210963 (php-src) | kind=add_only | hunks=1 | span=1 | guard_dist=1 | slice_covers_patch=True

```diff
--- 
+++ 
@@ -1,4 +1,5 @@
 utf32be_mbc_to_code(const UChar* p, const UChar* end ARG_UNUSED)
 {
+  if (end - p < 4) return 0;
   return (OnigCodePoint )(((p[0] * 256 + p[1]) * 256 + p[2]) * 256 + p[3]);
 }
```

Lát cắt ngược trên `func_f` từ dòng `3`:

```c
    0 | utf32be_mbc_to_code(const UChar* p, const UChar* end ARG_UNUSED)
+   2 |   if (end - p < 4) return 0;
*   3 |   return (OnigCodePoint )(((p[0] * 256 + p[1]) * 256 + p[2]) * 256 + p[3]);
```

