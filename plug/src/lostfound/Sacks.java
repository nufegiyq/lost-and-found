package lostfound;
import java.io.*;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.LocalDateTime;
import java.time.temporal.ChronoUnit;
import java.util.*;
import java.util.logging.*;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.inventory.ItemStack;

/** The gremlins' cupboard: one file per sack, replaced in a single step, so a crash leaves either the old file or the new one. */
public class Sacks {
    /** TAKING: saved, but the player's own file may not know yet. HELD: the gremlin has it. */
    public enum State { TAKING, HELD }
    public static final class Sack {
        public UUID id = UUID.randomUUID(), owner; public String name, who, world; public double x, y, z; public boolean deadly, claimed; public String why = "";
        public State state = State.TAKING; public long made = System.currentTimeMillis(); public int round;
        public List<ItemStack> items = new ArrayList<>(); public List<Integer> slots = new ArrayList<>();          // slots: where each stack was worn or carried, -1 if unknown
        /** What will be left once the handover numbered 'round' has gone through; null when none is under way. */
        public List<ItemStack> rest; public List<Integer> restSlots;
        public String shortId() { return id.toString().substring(0, 8); }
        public String receipt() { return id + ":" + round; }
    }
    private final Path dir, log; private final Logger logger; private final Map<UUID, Sack> all = new LinkedHashMap<>(); public int unreadable;     // by owner: one sack each

    public Sacks(Path base, Logger logger) throws IOException {
        this.logger = logger; dir = base.resolve("sacks"); log = base.resolve("rescues.log"); Files.createDirectories(dir);
        List<Sack> found = new ArrayList<>();
        try (var files = Files.newDirectoryStream(dir, "*.yml")) {
            for (Path f : files) try { found.add(read(f)); } catch (Exception e) { unreadable++; logger.log(Level.SEVERE, "Could not read sack " + f.getFileName() + ". The file is kept as it is.", e); }
        }
        found.sort(Comparator.comparingLong(s -> s.made));
        for (Sack s : found) if (all.putIfAbsent(s.owner, s) != null) { unreadable++; logger.severe("Second sack for one player, left alone: " + s.id); }
    }
    public Collection<Sack> all() { return all.values(); }
    public Sack of(UUID owner) { return all.get(owner); }

    private static String pack(List<ItemStack> l) { return l.isEmpty() ? "" : Base64.getEncoder().encodeToString(ItemStack.serializeItemsAsBytes(l)); }
    private static List<ItemStack> unpack(String s, int n) throws IOException {
        List<ItemStack> l = s.isEmpty() ? new ArrayList<>() : new ArrayList<>(Arrays.asList(ItemStack.deserializeItemsFromBytes(Base64.getDecoder().decode(s))));
        if (l.size() != n) throw new IOException("expected " + n + " stacks, found " + l.size());
        return l;
    }
    private Sack read(Path f) throws Exception {
        YamlConfiguration y = new YamlConfiguration(); y.loadFromString(Files.readString(f)); Sack s = new Sack();
        s.id = UUID.fromString(y.getString("id")); s.owner = UUID.fromString(y.getString("owner")); s.name = y.getString("name"); s.who = y.getString("who"); s.world = y.getString("world"); s.x = y.getDouble("x"); s.y = y.getDouble("y"); s.z = y.getDouble("z");
        s.deadly = y.getBoolean("deadly"); s.why = y.getString("why", ""); s.claimed = y.getBoolean("claimed"); s.state = State.valueOf(y.getString("state")); s.made = y.getLong("made"); s.round = y.getInt("round");
        s.slots = new ArrayList<>(y.getIntegerList("slots")); s.items = unpack(y.getString("items", ""), s.slots.size());
        if (y.contains("rest-slots")) { s.restSlots = new ArrayList<>(y.getIntegerList("rest-slots")); s.rest = unpack(y.getString("rest", ""), s.restSlots.size()); }
        return s;
    }
    /** Saves, then reads the file back and compares, so "saved" is never a guess. */
    public void save(Sack s) throws IOException {
        YamlConfiguration y = new YamlConfiguration();
        y.set("id", s.id.toString()); y.set("owner", s.owner.toString()); y.set("name", s.name); y.set("who", s.who); y.set("world", s.world); y.set("x", s.x); y.set("y", s.y); y.set("z", s.z);
        y.set("deadly", s.deadly); y.set("why", s.why); y.set("claimed", s.claimed); y.set("state", s.state.name()); y.set("made", s.made); y.set("round", s.round); y.set("slots", s.slots);
        if (s.rest != null) { y.set("rest-slots", s.restSlots); }
        try {
            y.set("items", pack(s.items)); if (s.rest != null) y.set("rest", pack(s.rest));
            Path f = file(s), t = dir.resolve(s.id + ".tmp");
            try (FileChannel c = FileChannel.open(t, StandardOpenOption.CREATE, StandardOpenOption.TRUNCATE_EXISTING, StandardOpenOption.WRITE)) { ByteBuffer b = ByteBuffer.wrap(y.saveToString().getBytes(StandardCharsets.UTF_8)); while (b.hasRemaining()) c.write(b); c.force(true); }
            Sack back = read(t); if (!back.items.equals(s.items) || !Objects.equals(back.rest, s.rest)) throw new IOException("the saved items differ");
            Files.move(t, f, StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING);
        } catch (IOException e) { throw e; } catch (Exception e) { throw new IOException(e); }
        try (FileChannel d = FileChannel.open(dir, StandardOpenOption.READ)) { d.force(true); } catch (IOException ignored) { }   // not every system allows this
        all.put(s.owner, s);
    }
    public void delete(Sack s) { all.remove(s.owner, s); try { Files.deleteIfExists(file(s)); } catch (IOException e) { logger.log(Level.WARNING, "Could not delete sack " + s.shortId(), e); } }
    private Path file(Sack s) { return dir.resolve(s.id + ".yml"); }

    /** A plain list of what happened to every sack, for sorting out any argument later. */
    public void note(String what, Sack s, List<ItemStack> items) {
        StringBuilder b = new StringBuilder(LocalDateTime.now().truncatedTo(ChronoUnit.SECONDS) + " " + s.shortId() + " " + what + ", " + s.name + " (" + s.who + "):");
        for (ItemStack i : items) b.append(' ').append(i.getAmount()).append('x').append(i.getType().getKey().getKey());
        try { Files.writeString(log, b.append('\n'), StandardOpenOption.CREATE, StandardOpenOption.APPEND); } catch (IOException e) { logger.log(Level.WARNING, "Could not write rescues.log", e); }
    }
}
