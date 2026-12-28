package lostfound;
import java.util.*;
import java.util.logging.Level;
import lostfound.Sacks.*;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.*;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.*;
import org.bukkit.event.inventory.*;
import org.bukkit.event.player.*;
import org.bukkit.inventory.*;
import org.bukkit.persistence.*;

/**
 * Taking someone's things when they die, and giving them back.
 * The player's own save file carries small receipts in the same file as their items, so after a crash we can tell for certain which steps went through.
 */
public class Rescue implements Listener {
    private final LostFoundPlugin plugin; public final Sacks sacks; private final Random random = new Random();
    private final NamespacedKey taken, given, freeAt, lastWho;
    public String crashAt;             // tests only: stop the whole server dead at this point
    public Rescue(LostFoundPlugin plugin, Sacks sacks) { this.plugin = plugin; this.sacks = sacks; taken = key("taken"); given = key("given"); freeAt = key("free_at"); lastWho = key("last_who"); }
    private NamespacedKey key(String s) { return new NamespacedKey(plugin, s); }
    private void point(String here) { if (here.equals(crashAt)) { plugin.getLogger().warning("TEST CRASH at " + here); Runtime.getRuntime().halt(1); } }
    static Component text(String s) { return Component.text(s, NamedTextColor.GOLD); }

    // ---- the favor ----
    public long waitMillis(Player p) { return Math.max(0, p.getPersistentDataContainer().getOrDefault(freeAt, PersistentDataType.LONG, 0L) - System.currentTimeMillis()); }
    public void forgive(Player p) { p.getPersistentDataContainer().remove(freeAt); }

    // ---- taking (dead last, so whatever other plugins decided about this death is already final) ----
    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true) public void onDeath(PlayerDeathEvent e) {
        Player p = e.getEntity();
        if (e.getKeepInventory() || e.getDrops().isEmpty() || p.getKiller() != null || waitMillis(p) > 0 || sacks.of(p.getUniqueId()) != null || !p.hasPermission("lostfound.use")) return;
        Sack s = new Sack(); Location l = p.getLocation(); s.owner = p.getUniqueId(); s.name = p.getName(); s.world = l.getWorld().getKey().toString(); s.x = l.getX(); s.y = l.getY(); s.z = l.getZ();
        String was = p.getPersistentDataContainer().get(lastWho, PersistentDataType.STRING); List<String> crew = new ArrayList<>(LostFoundPlugin.CREW); crew.remove(was); s.who = crew.get(random.nextInt(crew.size()));
        s.why = danger(l, p.getLastDamageCause()); s.deadly = !s.why.isEmpty();
        ItemStack[] had = p.getInventory().getContents(); boolean[] used = new boolean[had.length];
        for (ItemStack i : e.getDrops()) {                     // what really drops is what counts; the inventory only tells us where it was
            if (i == null || i.isEmpty()) continue;
            int at = -1; for (int k = 0; k < had.length && at < 0; k++) if (!used[k] && i.equals(had[k])) { at = k; used[k] = true; }
            s.items.add(i.clone()); s.slots.add(at);
        }
        if (s.items.isEmpty()) return;
        try { sacks.save(s); } catch (Exception x) { sacks.delete(s); plugin.getLogger().log(Level.SEVERE, "Could not save a sack, so " + p.getName() + "'s things drop as usual", x); return; }
        point("sack-saved");
        e.getDrops().clear();
        p.getPersistentDataContainer().set(taken, PersistentDataType.STRING, s.id.toString()); p.getPersistentDataContainer().set(lastWho, PersistentDataType.STRING, s.who);
        sacks.note("TAKEN" + (s.deadly ? " out of " + s.why : ""), s, s.items);
        Bukkit.getScheduler().runTask(plugin, () -> {          // by now the inventory is empty
            if (p.isOnline()) p.saveData();                    // someone who quit in between was saved by quitting
            point("player-saved"); settle(s);
        });
    }
    private void settle(Sack s) { if (sacks.of(s.owner) != s || s.state == State.HELD) return; s.state = State.HELD; try { sacks.save(s); } catch (Exception x) { plugin.getLogger().log(Level.SEVERE, "Could not mark sack " + s.shortId() + " as held; it is still safe", x); } }
    static String danger(Location l, EntityDamageEvent hit) {
        if (l.getY() < l.getWorld().getMinHeight() || hit != null && hit.getCause() == EntityDamageEvent.DamageCause.VOID) return "the void";
        for (Block b : List.of(l.getBlock(), l.clone().add(0, -.4, 0).getBlock())) { if (b.getType() == Material.LAVA) return "lava"; if (b.getType() == Material.FIRE || b.getType() == Material.SOUL_FIRE) return "fire"; }
        if (hit != null && hit.getCause() == EntityDamageEvent.DamageCause.LAVA) return "lava";
        return "";
    }

    // ---- after a crash: compare the sack with the receipts in the player's own file ----
    /** Called when a player joins. Leaves their sack, if any, in a state that is certain to be right. */
    public void recover(Player p) {
        Sack s = sacks.of(p.getUniqueId()); if (s == null) return;
        try {
            if (s.rest != null) {
                boolean went = s.receipt().equals(p.getPersistentDataContainer().get(given, PersistentDataType.STRING));
                plugin.getLogger().info("Sack " + s.shortId() + ": the last handover " + (went ? "did" : "did not") + " go through before the server stopped");
                if (went) { finish(s); s = sacks.of(p.getUniqueId()); if (s == null) return; } else { s.rest = null; s.restSlots = null; sacks.save(s); }
            }
            if (s.state == State.TAKING) {
                if (!s.id.toString().equals(p.getPersistentDataContainer().get(taken, PersistentDataType.STRING)) && hasAll(p, s.items)) {
                    plugin.getLogger().info("Sack " + s.shortId() + ": the server stopped before " + p.getName() + "'s death was saved, and they still have everything"); sacks.note("CANCELLED, never lost", s, s.items); sacks.delete(s); return;
                }
                settle(s);
            }
        } catch (Exception x) { plugin.getLogger().log(Level.SEVERE, "Could not tidy sack " + s.shortId(), x); }
    }
    private static boolean hasAll(Player p, List<ItemStack> want) {
        List<ItemStack> have = new ArrayList<>(); for (ItemStack i : p.getInventory().getContents()) if (i != null) have.add(i.clone());
        for (ItemStack w : want) { int left = w.getAmount(); for (ItemStack h : have) if (left > 0 && h.isSimilar(w)) { int n = Math.min(left, h.getAmount()); h.setAmount(h.getAmount() - n); left -= n; } if (left > 0) return false; }
        return true;
    }

    // ---- giving back ----
    private void finish(Sack s) throws java.io.IOException {      // the receipt is safe in the player's file, so the sack may forget what it gave
        if (s.rest.isEmpty()) { sacks.delete(s); return; }
        s.items = s.rest; s.slots = s.restSlots; s.rest = null; s.restSlots = null; s.round++; s.claimed = true; sacks.save(s);
    }
    private int tip(Sack s) {
        for (String t : plugin.getConfig().getStringList("tips")) for (int i = 0; i < s.items.size(); i++) { ItemStack k = s.items.get(i); if (k.getType().getKey().getKey().equals(t) && k.getAmount() > 1 && !k.hasItemMeta()) return i; }
        return -1;
    }
    /** Hands over as much as fits. Returns false if nothing did. */
    public boolean give(Player p) {
        Sack s = sacks.of(p.getUniqueId()); if (s == null || s.state != State.HELD || p.isDead() || !p.isOnline()) return false;
        PlayerInventory inv = p.getInventory(); ItemStack[] before = inv.getContents(); for (int i = 0; i < before.length; i++) if (before[i] != null) before[i] = before[i].clone();
        List<ItemStack> todo = new ArrayList<>(); s.items.forEach(i -> todo.add(i.clone())); int had = todo.stream().mapToInt(ItemStack::getAmount).sum(), t = s.claimed ? -1 : tip(s); String tipName = null;
        if (t >= 0) { tipName = todo.get(t).getType().getKey().getKey().replace('_', ' '); todo.get(t).setAmount(todo.get(t).getAmount() - 1); had--; }
        List<ItemStack> rest = new ArrayList<>(); List<Integer> restSlots = new ArrayList<>(); boolean[] done = new boolean[todo.size()];
        for (int i = 0; i < todo.size(); i++) { int at = s.slots.get(i); if (at >= 0 && at < inv.getSize() && (inv.getItem(at) == null || inv.getItem(at).isEmpty())) { inv.setItem(at, todo.get(i)); done[i] = true; } }      // back where it was
        for (int i = 0; i < todo.size(); i++) if (!done[i]) for (ItemStack left : inv.addItem(todo.get(i)).values()) { rest.add(left.clone()); restSlots.add(s.slots.get(i)); }
        int left = rest.stream().mapToInt(ItemStack::getAmount).sum();
        if (left == had) { inv.setContents(before); p.sendMessage(text("Your pockets are full. Make some room, then tap him again.")); return false; }
        List<ItemStack> was = s.items; boolean first = !s.claimed; PersistentDataContainer d = p.getPersistentDataContainer();
        s.rest = rest; s.restSlots = restSlots;
        try { sacks.save(s); } catch (Exception x) {
            s.rest = null; s.restSlots = null; inv.setContents(before); plugin.getLogger().log(Level.SEVERE, "Could not save sack " + s.shortId() + ", nothing was handed over", x);
            p.sendMessage(text("Something is wrong with his cupboard. He still has everything. Please tell an admin.")); return false;
        }
        point("rest-saved");
        d.set(given, PersistentDataType.STRING, s.receipt()); if (first) d.set(freeAt, PersistentDataType.LONG, System.currentTimeMillis() + (long) (plugin.getConfig().getDouble("hours-between-rescues", 24) * 3600_000));
        p.saveData();                                           // items, receipt and favor, all in one file
        point("given");
        sacks.note(left > 0 ? "PARTLY GIVEN BACK, " + left + " still in the sack" : "GIVEN BACK", s, was);
        try { finish(s); } catch (Exception x) { plugin.getLogger().log(Level.SEVERE, "Sack " + s.shortId() + " was handed over, but that could not be saved. It will be put right when they next join.", x); }
        if (first) p.sendMessage(text("You have your things back." + (tipName != null ? " He kept one " + tipName + " for his trouble." : "") + " He's off duty for you for " + hours() + "."));
        if (left > 0) p.sendMessage(text("Not everything fitted. He'll hold on to the rest: make some room, then tap him again.")); else if (!first) p.sendMessage(text("That's everything."));
        return true;
    }
    private String hours() { double h = plugin.getConfig().getDouble("hours-between-rescues", 24); return h == Math.rint(h) ? (long) h + (h == 1 ? " hour" : " hours") : h + " hours"; }
    /** They'd rather keep the favor: everything lands where they died, as if he had never been there. */
    private void leave(Player p, Sack s) {
        World w = Bukkit.getWorld(NamespacedKey.fromString(s.world));
        if (w == null) { p.sendMessage(text("He can't get back to that place right now, so he's keeping it all for you.")); return; }
        Location l = new Location(w, s.x, s.y, s.z);
        w.getChunkAtAsync(l).thenAccept(c -> {
            if (sacks.of(p.getUniqueId()) != s || s.claimed || s.rest != null) return;
            sacks.note("LEFT where they died" + (s.deadly ? ", in " + s.why : ""), s, s.items); sacks.delete(s);
            if (l.getY() >= w.getMinHeight() - 32) for (ItemStack i : s.items) w.dropItem(l, i, it -> it.setVelocity(new org.bukkit.util.Vector((random.nextDouble() - .5) * .1, .1, (random.nextDouble() - .5) * .1)));
            p.sendMessage(text(s.deadly ? "As you wish. They're gone." : "He put everything back where you died: " + (int) Math.floor(s.x) + ", " + (int) Math.floor(s.y) + ", " + (int) Math.floor(s.z) + ". It lasts five minutes once you're near. You still have your favor."));
            plugin.settled(p, false);
        });
    }

    // ---- the choice, in an ordinary chest window so both games can use it ----
    private static final class Window implements InventoryHolder { Inventory inv; UUID sack; boolean sure, done; @Override public Inventory getInventory() { return inv; } }
    private static ItemStack button(Material m, String name, String... lore) {
        ItemStack i = new ItemStack(m); i.editMeta(x -> { x.displayName(Component.text(name, NamedTextColor.WHITE).decoration(TextDecoration.ITALIC, false)); x.lore(Arrays.stream(lore).map(l -> (Component) Component.text(l, NamedTextColor.GRAY).decoration(TextDecoration.ITALIC, false)).toList()); }); return i;
    }
    /** Someone tapped the gremlin who has their things. */
    public void tapped(Player p) {
        Sack s = sacks.of(p.getUniqueId()); if (s == null || s.state != State.HELD) return;
        if (s.claimed) { boolean ok = give(p); if (ok) plugin.settled(p, true); return; }
        open(p, s, false);
    }
    private void open(Player p, Sack s, boolean sure) {
        Window w = new Window(); w.sack = s.id; w.sure = sure; w.inv = Bukkit.createInventory(w, 27, Component.text(sure ? "They'll be gone. Sure?" : "Want your things back?"));
        w.inv.setItem(11, button(Material.CHEST, "Yes, give it all back", "Uses your favor.", "He's off duty for you", "for " + hours() + " after this."));
        List<String> l = new ArrayList<>(); for (int i = 0; i < Math.min(8, s.items.size()); i++) l.add(s.items.get(i).getAmount() + " " + s.items.get(i).getType().getKey().getKey().replace('_', ' ')); if (s.items.size() > 8) l.add("and " + (s.items.size() - 8) + " more");
        w.inv.setItem(13, button(Material.BUNDLE, "What he has", l.toArray(new String[0])));
        w.inv.setItem(15, s.deadly ? button(sure ? Material.TNT : Material.LAVA_BUCKET, sure ? "Yes, lose it all" : "No, save my favor", "You died in " + s.why + ".", "Everything will be lost for good.") : button(Material.COMPASS, "No, save my favor", "He leaves it where you died.", "You go and get it yourself."));
        p.openInventory(w.inv);
    }
    @EventHandler(priority = EventPriority.HIGHEST) public void onDrag(InventoryDragEvent e) { if (e.getView().getTopInventory().getHolder(false) instanceof Window) e.setCancelled(true); }
    @EventHandler(priority = EventPriority.HIGHEST) public void onClick(InventoryClickEvent e) {
        if (!(e.getView().getTopInventory().getHolder(false) instanceof Window w) || !(e.getWhoClicked() instanceof Player p)) return;
        e.setCancelled(true); int at = e.getRawSlot(); if (w.done || at != 11 && at != 15) return;
        w.done = true;
        Bukkit.getScheduler().runTask(plugin, () -> {
            Sack s = sacks.of(p.getUniqueId()); if (!p.isOnline() || p.isDead() || s == null || !s.id.equals(w.sack) || s.claimed) return;
            if (at == 15 && s.deadly && !w.sure) { open(p, s, true); return; }
            p.closeInventory();
            if (at == 11) { if (give(p)) plugin.settled(p, true); } else leave(p, s);
        });
    }
}
