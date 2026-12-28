package lostfound;
import com.sun.net.httpserver.HttpServer;
import io.papermc.paper.event.player.PrePlayerAttackEntityEvent;
import java.io.*;
import java.net.InetSocketAddress;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.command.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.*;
import org.bukkit.event.player.*;
import org.bukkit.plugin.java.JavaPlugin;
import org.geysermc.geyser.api.GeyserApi;

/** The Lost and Found: five gremlins, one of whom turns up at random with whatever you lost when you died. */
public class LostFoundPlugin extends JavaPlugin implements Listener {
    public static final List<String> CREW = List.of("clerk", "moss", "barrel", "gopher", "packrat");
    private static final Map<String, String> HELLO = Map.of("clerk", "Sign here. And here. And stop dying.", "moss", "I didn't take it. It stuck.", "barrel", "Nobody's home. Here's your sword.", "gopher", "Mmf. Mmf mmmf mmf.", "packrat", "I kept it all safe. Even the dirt.");
    private static final Map<String, String> NAMES = Map.of("clerk", "The Clerk", "moss", "The Moss One", "barrel", "The Barrel", "gopher", "The Gopher", "packrat", "The Pack Rat");
    private static final UUID PACK = UUID.fromString("a3d1f6b8-2c57-4e0b-9b64-7f0e52c8d913");
    private static final int PORT = Integer.getInteger("lostfound.port", 8779);        // only reachable from this computer
    private enum Phase { COMING, HERE, LEAVING }
    /** One gremlin on one errand. 'forWhom' is null when an operator only wants to look at him. */
    private final class Visit { Mob mob; Body body; String who; UUID forWhom, near; Phase phase = Phase.COMING; int ticks, idle; boolean settled, stay; }
    private final Map<UUID, String> ids = new ConcurrentHashMap<>(); private final Set<UUID> hasPack = new HashSet<>(); private final List<Visit> visits = new ArrayList<>();
    private final Map<String, Rig> rigs = new HashMap<>(); private final Map<UUID, Integer> notBefore = new HashMap<>(), lastTap = new HashMap<>(); private final Random random = new Random();
    private HttpServer web; private byte[] pack, hash; private volatile String packUrl;      // set only once the address has been checked
    private int ticks; private Rescue rescue; private Sacks sacks;

    @Override public void onEnable() {
        saveDefaultConfig();
        try (InputStream r = getResource("rig.txt"); InputStream z = getResource("lostfound-java.zip")) {
            List<String> lines = new BufferedReader(new InputStreamReader(r)).lines().toList(); for (String w : CREW) rigs.put(w, new Rig(w, lines));
            pack = z.readAllBytes(); hash = MessageDigest.getInstance("SHA-1").digest(pack);
            sacks = new Sacks(getDataFolder().toPath(), getLogger()); rescue = new Rescue(this, sacks);
        } catch (Exception e) { throw new IllegalStateException("Could not start the Lost and Found", e); }
        System.getProperties().put("lostfound.ids", ids);     // the Geyser extension reads this
        getServer().getPluginManager().registerEvents(this, this); getServer().getPluginManager().registerEvents(rescue, this);
        getServer().getScheduler().runTaskTimer(this, this::tick, 20, 1);
        for (Player p : getServer().getOnlinePlayers()) rescue.recover(p);
        getLogger().info("Ready: " + CREW.size() + " gremlins, " + sacks.all().size() + " sacks in the cupboard" + (sacks.unreadable > 0 ? ", " + sacks.unreadable + " UNREADABLE" : ""));
        checkPack();
    }
    @Override public void onDisable() { if (web != null) web.stop(0); new ArrayList<>(visits).forEach(this::remove); System.getProperties().remove("lostfound.ids"); }
    private void remove(Visit v) { v.body.remove(); ids.remove(v.mob.getUniqueId()); v.mob.remove(); visits.remove(v); }
    private void poof(Visit v) { v.mob.getWorld().spawnParticle(Particle.POOF, v.mob.getLocation().add(0, .5, 0), 10, .3, .3, .3, .02); remove(v); }

    // ---- coming and going ----
    private Visit visitFor(UUID u) { return visits.stream().filter(v -> u.equals(v.forWhom)).findFirst().orElse(null); }
    private boolean come(Player p, String who, UUID forWhom, double far) {
        Location best = null; double f = Math.toRadians(p.getLocation().getYaw() + 90);
        for (double away = far; away >= 1 && best == null; away -= 1) for (int i = 0; i < 16 && best == null; i++) {
            double at = f + (i % 2 == 0 ? i : -i - 1) * Math.PI / 16;
            Location g = ground(p.getLocation().add(Math.cos(at) * away, 0, Math.sin(at) * away), 3);
            if (g != null && visits.stream().noneMatch(v -> v.mob.getWorld() == g.getWorld() && v.mob.getLocation().distanceSquared(g) < 2)) best = g;
        }
        if (best == null) return false;
        Location at = best; at.setDirection(p.getLocation().toVector().subtract(at.toVector())); at.setPitch(0);
        Visit v = new Visit(); v.who = who; v.forWhom = forWhom; v.near = p.getUniqueId();
        v.mob = at.getWorld().spawn(at, Fox.class, m -> {
            ids.put(m.getUniqueId(), who);                    // before any player is told about him
            m.setVisibleByDefault(false); m.setAdult(); m.setPersistent(false); m.setRemoveWhenFarAway(false); m.setSilent(true); m.setCanPickupItems(false); m.setInvulnerable(true); m.addScoreboardTag("lostfound_gremlin");
            m.getEquipment().clear(); m.getAttribute(org.bukkit.attribute.Attribute.MOVEMENT_SPEED).setBaseValue(.2);
        });
        Bukkit.getMobGoals().removeAllGoals(v.mob); v.body = new Body(v.mob, rigs.get(who)); visits.add(v); Bukkit.getOnlinePlayers().forEach(q -> reveal(q, v));
        if (who.equals("gopher")) { Block b = at.clone().add(0, -1, 0).getBlock(); at.getWorld().spawnParticle(Particle.BLOCK, at.clone().add(0, .1, 0), 40, .3, .1, .3, b.getBlockData()); at.getWorld().playSound(at, Sound.BLOCK_ROOTED_DIRT_BREAK, 1f, .8f); }
        else at.getWorld().spawnParticle(Particle.POOF, at.clone().add(0, .5, 0), 8, .3, .3, .3, .02);
        at.getWorld().playSound(at, Sound.ITEM_BUNDLE_INSERT, .8f, .8f); return true;
    }
    private void go(Visit v, Phase p) { v.phase = p; v.ticks = 0; }
    private void leave(Visit v) {
        if (v.forWhom != null) notBefore.put(v.forWhom, ticks + 6000);          // not settled yet: he asks again in five minutes
        go(v, Phase.LEAVING); Location l = v.mob.getLocation(); double g = random.nextDouble() * Math.PI * 2;
        for (int i = 0; i < 12; i++) { Location to = ground(l.clone().add(Math.cos(g + i * .5) * 10, 0, Math.sin(g + i * .5) * 10), 4); if (to != null && v.mob.getPathfinder().moveTo(to, 1.3)) break; }
    }
    /** The player has decided. If there is nothing more to hold, he goes home. */
    void settled(Player p, boolean gave) {
        Visit v = visitFor(p.getUniqueId()); if (v == null) return;
        v.idle = 0; v.mob.getWorld().playSound(v.mob.getLocation(), gave ? Sound.ITEM_BUNDLE_DROP_CONTENTS : Sound.ITEM_BUNDLE_REMOVE_ONE, 1f, 1f);
        if (gave) v.mob.getWorld().spawnParticle(Particle.HAPPY_VILLAGER, v.mob.getLocation().add(0, 1, 0), 8, .4, .4, .4, 0);
        if (sacks.of(p.getUniqueId()) == null) { v.settled = true; }
    }
    private void greet(Player p, Visit v) {
        Sacks.Sack s = sacks.of(p.getUniqueId()); if (s == null) return;
        p.sendMessage(net.kyori.adventure.text.Component.text(NAMES.get(v.who) + ": ", net.kyori.adventure.text.format.NamedTextColor.YELLOW).append(net.kyori.adventure.text.Component.text("\"" + HELLO.get(v.who) + "\"", net.kyori.adventure.text.format.NamedTextColor.WHITE)));
        p.sendMessage(Rescue.text(s.claimed ? "He still has the rest of your things. Tap him to take them." : "He has everything you lost. Tap him to choose."));
        v.mob.getWorld().playSound(v.mob.getLocation(), Sound.ENTITY_VILLAGER_TRADE, .6f, v.who.equals("moss") ? .7f : 1.5f);
    }
    private boolean ready(Player p) { return !p.isDead() && !p.isSleeping() && p.getGameMode() != GameMode.SPECTATOR; }

    private void tick() {
        ticks++;
        if (ticks % 10 == 0) for (Player p : Bukkit.getOnlinePlayers()) {
            UUID u = p.getUniqueId(); Sacks.Sack s = sacks.of(u);
            if (s == null || s.state != Sacks.State.HELD || visitFor(u) != null || !ready(p) || ticks < notBefore.getOrDefault(u, 0)) continue;
            if (!come(p, s.who, u, 7)) { notBefore.put(u, ticks + 1800); p.sendMessage(Rescue.text("A gremlin has your things, but can't reach you here. Find some open ground, or type /gremlin.")); }
        }
        for (Visit v : new ArrayList<>(visits)) {
            Player p = Bukkit.getPlayer(v.near); v.ticks++; v.idle++;
            if (!v.mob.isValid()) { remove(v); if (v.forWhom != null) notBefore.put(v.forWhom, ticks + 100); continue; }
            if (p == null || p.getWorld() != v.mob.getWorld() || !ready(p)) { poof(v); if (v.forWhom != null) notBefore.put(v.forWhom, ticks + 60); continue; }
            Player look = null; double best = 12 * 12; for (Player q : v.mob.getWorld().getPlayers()) { double d = q.getLocation().distanceSquared(v.mob.getLocation()); if (d < best && q.getGameMode() != GameMode.SPECTATOR) { best = d; look = q; } }
            v.body.tick(look); boolean moving = v.mob.getPathfinder().hasPath(); if (!moving && look != null && ticks % 2 == 0) v.mob.lookAt(look);
            double d = p.getLocation().distance(v.mob.getLocation());
            if (d > 28 && v.phase != Phase.LEAVING) { poof(v); if (v.forWhom != null) notBefore.put(v.forWhom, ticks + 40); continue; }      // they teleported: he walks up again once their game has loaded the new place. Blinking along at once can leave him invisible
            switch (v.phase) {
                case COMING -> {
                    if (d < 2.4) { v.mob.getPathfinder().stopPathfinding(); go(v, Phase.HERE); v.idle = 0; if (v.forWhom != null) greet(p, v); }
                    else if (v.ticks > 200) { Location g = beside(p); if (g != null) { v.mob.teleport(g); } go(v, Phase.HERE); v.idle = 0; if (v.forWhom != null) greet(p, v); }
                    else if (v.ticks % 10 == 1) v.mob.getPathfinder().moveTo(p.getLocation(), 1.25);
                }
                case HERE -> {
                    if (v.settled) { if (v.idle > 50) { v.forWhom = null; leave(v); } }
                    else if (v.stay) { }
                    else if (v.idle > (v.forWhom == null ? 6000 : 2400)) leave(v);
                    else if (d > 3.5 && v.ticks % 15 == 0) v.mob.getPathfinder().moveTo(p.getLocation(), d > 8 ? 1.4 : 1.1);
                    else if (d < 2 && moving) v.mob.getPathfinder().stopPathfinding();
                }
                case LEAVING -> { if (v.ticks > 100 || v.ticks > 15 && !moving) poof(v); }
            }
        }
    }
    private Location beside(Player p) { for (double r = 2; r >= .9; r -= .5) for (int i = 0; i < 12; i++) { Location g = ground(p.getLocation().add(Math.cos(i * .52) * r, 0, Math.sin(i * .52) * r), 2); if (g != null) return g; } return null; }
    private static Location ground(Location l, int reach) {
        World w = l.getWorld(); if (!w.isChunkLoaded(l.getBlockX() >> 4, l.getBlockZ() >> 4)) return null;
        for (int i = 0; i <= reach * 2; i++) {
            Block b = l.getBlock().getRelative(0, i % 2 == 0 ? -i / 2 : (i + 1) / 2, 0), up = b.getRelative(0, 1, 0), down = b.getRelative(0, -1, 0);
            if (b.isPassable() && !b.isLiquid() && b.getType() != Material.FIRE && b.getType() != Material.SOUL_FIRE && up.isPassable() && !up.isLiquid() && down.isSolid() && down.getType() != Material.MAGMA_BLOCK && !Tag.LEAVES.isTagged(down.getType())) return b.getLocation().add(.5, 0, .5);
        }
        return null;
    }

    // ---- who sees which body ----
    private static boolean bedrock(Player p) { return Bukkit.getPluginManager().isPluginEnabled("Geyser-Spigot") && Phone.uses(p); }
    private static final class Phone { static boolean uses(Player p) { return GeyserApi.api().connectionByUuid(p.getUniqueId()) != null; } }
    private void reveal(Player p, Visit v) { if (!bedrock(p) && hasPack.contains(p.getUniqueId())) { p.hideEntity(this, v.mob); v.body.show(this, p); } else { v.body.hide(this, p); p.showEntity(this, v.mob); } }
    @EventHandler public void onJoin(PlayerJoinEvent e) {
        Player p = e.getPlayer(); hasPack.remove(p.getUniqueId()); rescue.recover(p); notBefore.put(p.getUniqueId(), ticks + 100); visits.forEach(v -> reveal(p, v));
        offerPack(p);
    }
    private void offerPack(Player p) { String url = packUrl; if (url != null && !bedrock(p)) p.addResourcePack(PACK, url, hash, "This lets you see the gremlins properly.", false); }
    /** Java players are only sent to the address if it holds exactly the pack this plugin was built with. Until then they see a plain fox. */
    private void checkPack() {
        String set = getConfig().getString("java-pack-url"), url = set == null ? "" : set.trim(); packUrl = null;
        if (web != null) { web.stop(0); web = null; }
        if (url.isEmpty()) { getLogger().info("No java-pack-url, so Java players see a plain fox"); return; }
        if (url.equals("local")) try {
            web = HttpServer.create(new InetSocketAddress("127.0.0.1", PORT), 0);
            web.createContext("/lostfound.zip", x -> { x.getResponseHeaders().set("Content-Type", "application/zip"); x.sendResponseHeaders(200, pack.length); try (OutputStream o = x.getResponseBody()) { o.write(pack); } }); web.start();
            url = "http://127.0.0.1:" + PORT + "/lostfound.zip";
        } catch (IOException e) { getLogger().warning("Could not serve the Java pack: " + e.getMessage()); return; }
        String at = url;
        getServer().getScheduler().runTaskAsynchronously(this, () -> {
            String wrong;
            try (var http = java.net.http.HttpClient.newBuilder().followRedirects(java.net.http.HttpClient.Redirect.NORMAL).connectTimeout(java.time.Duration.ofSeconds(15)).build()) {
                var r = http.send(java.net.http.HttpRequest.newBuilder(java.net.URI.create(at)).timeout(java.time.Duration.ofSeconds(30)).build(), java.net.http.HttpResponse.BodyHandlers.ofByteArray());
                wrong = r.statusCode() != 200 ? "it answered " + r.statusCode() : Arrays.equals(r.body(), pack) ? null : "it holds a different file";
            } catch (Exception e) { wrong = e.getClass().getSimpleName() + " " + e.getMessage(); }
            String why = wrong; if (!isEnabled()) return;
            getServer().getScheduler().runTask(this, () -> {
                if (why == null) { packUrl = at; getLogger().info("Java pack checked and ready"); Bukkit.getOnlinePlayers().stream().filter(p -> !hasPack.contains(p.getUniqueId())).forEach(this::offerPack); }
                else getLogger().warning("Java pack not used: " + why + ". Java players see a plain fox. Fix it, then type: gremlin pack");
            });
        });
    }
    @EventHandler public void onPack(PlayerResourcePackStatusEvent e) {
        if (!PACK.equals(e.getID())) return;
        getLogger().info("Java pack: " + e.getStatus());
        if (e.getStatus() == PlayerResourcePackStatusEvent.Status.SUCCESSFULLY_LOADED) { hasPack.add(e.getPlayer().getUniqueId()); visits.forEach(v -> reveal(e.getPlayer(), v)); }
    }
    @EventHandler public void onQuit(PlayerQuitEvent e) { hasPack.remove(e.getPlayer().getUniqueId()); lastTap.remove(e.getPlayer().getUniqueId()); }
    @EventHandler public void onRespawn(PlayerRespawnEvent e) { notBefore.put(e.getPlayer().getUniqueId(), ticks + 60); }

    // ---- being tapped, and never being hurt ----
    private Visit which(Entity e) { return visits.stream().filter(v -> v.mob.equals(e) || v.body.is(e)).findFirst().orElse(null); }
    @EventHandler public void onHit(PrePlayerAttackEntityEvent e) { if (which(e.getAttacked()) != null) e.setCancelled(true); }
    @EventHandler public void onDamage(EntityDamageEvent e) { if (which(e.getEntity()) != null) e.setCancelled(true); }
    @EventHandler public void onTarget(EntityTargetEvent e) { if (e.getTarget() != null && which(e.getTarget()) != null) e.setCancelled(true); }
    @EventHandler public void onTap(PlayerInteractEntityEvent e) {
        Visit v = which(e.getRightClicked()); if (v == null) return;
        e.setCancelled(true); if (e.getHand() != org.bukkit.inventory.EquipmentSlot.HAND) return;
        Player p = e.getPlayer(); Integer was = lastTap.put(p.getUniqueId(), Bukkit.getCurrentTick()); if (was != null && Bukkit.getCurrentTick() - was < 6) return;      // one tap can arrive twice
        if (!p.getUniqueId().equals(v.forWhom) || v.settled) { v.mob.getWorld().spawnParticle(Particle.HEART, v.mob.getLocation().add(0, 1.4, 0), 1, .2, .1, .2, 0); v.mob.getWorld().playSound(v.mob.getLocation(), Sound.ENTITY_VILLAGER_YES, .5f, 1.6f); return; }
        v.idle = 0; if (v.phase != Phase.HERE) { go(v, Phase.HERE); v.mob.getPathfinder().stopPathfinding(); }
        getServer().getScheduler().runTask(this, () -> { if (p.isOnline() && !p.isDead()) rescue.tapped(p); });
    }

    @Override public boolean onCommand(CommandSender s, Command c, String label, String[] a) {
        if (a.length == 0) {
            if (!(s instanceof Player p)) { s.sendMessage("Only a player can call them"); return true; }
            Sacks.Sack k = sacks.of(p.getUniqueId()); long w = rescue.waitMillis(p);
            if (k != null) { Visit v = visitFor(p.getUniqueId()); if (v == null || v.phase == Phase.LEAVING) { if (v != null) remove(v); notBefore.remove(p.getUniqueId()); p.sendMessage(Rescue.text("He's on his way with your things.")); } else p.sendMessage(Rescue.text("He's right here. Tap him!")); }
            else p.sendMessage(Rescue.text(w > 0 ? "Nobody has anything of yours. The next rescue is possible in " + (w > 5400_000 ? Math.round(w / 3600_000.0) + " hours" : Math.max(1, Math.round(w / 60_000.0)) + " minutes") + "." : "Nobody has anything of yours. If you die, they'll be there."));
            return true;
        }
        if (!s.hasPermission("lostfound.admin")) return false;
        Player p = a.length > 2 ? Bukkit.getPlayerExact(a[2]) : a.length > 1 && !a[0].equals("show") ? Bukkit.getPlayerExact(a[1]) : s instanceof Player me ? me : null;
        switch (a[0].toLowerCase(Locale.ROOT)) {
            case "list" -> { s.sendMessage(sacks.all().size() + " sacks in the cupboard"); for (Sacks.Sack k : sacks.all()) s.sendMessage(k.shortId() + " " + k.state + (k.claimed ? " (the rest)" : "") + " for " + k.name + ", kept by " + k.who + ", " + k.items.size() + " stacks"); }
            case "show" -> {                                  // only to look at, he has nothing for anyone
                if (p == null || a.length < 2 || !a[1].equals("all") && !CREW.contains(a[1])) { s.sendMessage("/gremlin show " + String.join(" | ", CREW) + " | all"); return true; }
                int n = 0; for (String w : a[1].equals("all") ? CREW : List.of(a[1])) if (come(p, w, null, 5)) n++; s.sendMessage(n + " on the way");
            }
            case "stay" -> { visits.stream().filter(v -> v.forWhom == null).forEach(v -> { v.stay = true; if (v.phase == Phase.COMING) go(v, Phase.HERE); v.mob.getPathfinder().stopPathfinding(); }); s.sendMessage("They will stand still"); }
            case "remove" -> { new ArrayList<>(visits).forEach(v -> { if (v.forWhom != null) notBefore.put(v.forWhom, ticks + 6000); remove(v); }); s.sendMessage("They have gone home. Anything they hold is safe"); }
            case "forgive" -> { if (p == null) s.sendMessage("Name a player who is online"); else { rescue.forgive(p); s.sendMessage(p.getName() + " can be rescued again"); } }
            case "pack" -> { reloadConfig(); checkPack(); s.sendMessage("Checking the Java pack address. The result goes to the server log"); }
            case "crashat" -> { if (!Boolean.getBoolean("lostfound.test")) return false; rescue.crashAt = a.length > 1 ? a[1] : null; s.sendMessage("crash point: " + rescue.crashAt); }
            default -> { s.sendMessage("/gremlin list | show <who> | stay | remove | forgive <player> | pack"); }
        }
        return true;
    }
}
