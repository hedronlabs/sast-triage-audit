# Examples

The triage specialist running on matched pairs. The same snippet appears twice, once vulnerable and once with escaping added. A scanner flags both with the same CWE-79 finding, and the specialist has to say which one actually bites.

The interesting part is the flip. When the only change is the escaping, the verdict moves with it. That is the whole job: keep the finding that matters, drop the one that does not.

These pairs are synthetic, built to isolate one variable. The honest numbers on a public benchmark, including what the model gets wrong, are in the [audit](../README.md).

### PHP, echoed straight into HTML

```php
<?php
$name = $_GET['name'];
?>
<div class="greeting">
  Hello, <?php echo $name; ?>!
</div>
```
> TRUE_POSITIVE (HIGH). User-controlled input reaches an output sink without context-aware escaping.

Add `htmlspecialchars` and change nothing else:

```php
  Hello, <?php echo htmlspecialchars($name, ENT_QUOTES, 'UTF-8'); ?>!
```
> FALSE_POSITIVE (HIGH). Input is escaped before the sink, so the finding is noise.

### JavaScript, innerHTML

```javascript
function render(userBio) {
  document.querySelector('#bio').innerHTML = userBio;
}
```
> TRUE_POSITIVE (HIGH). User-controlled input reaches an output sink without context-aware escaping.

Same function, wrapped in DOMPurify:

```javascript
  document.querySelector('#bio').innerHTML = DOMPurify.sanitize(userBio);
```
> FALSE_POSITIVE (HIGH). Input is sanitized before the sink, so the finding is noise.

### Python, Flask

```python
name = request.args.get('name', '')
return Markup('<h1>Hello ' + name + '</h1>')
```
> TRUE_POSITIVE (HIGH). User-controlled input reaches an output sink without context-aware escaping.

With `escape` around the name:

```python
return Markup('<h1>Hello %s</h1>') % escape(name)
```
> FALSE_POSITIVE (HIGH). Input is escaped before the sink, so the finding is noise.

### A caveat worth reading

This is a demo, not a benchmark. The pairs are synthetic and picked to show one thing cleanly. On messy real-world findings the model is weaker, and you can see the reasoning text is short and repeats itself across cases. The [audit](../README.md) is where the honest measurement lives.
