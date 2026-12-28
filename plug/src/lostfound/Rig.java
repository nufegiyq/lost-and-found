package lostfound;
import java.util.*;
import org.joml.*;
import java.lang.Math;

/** One gremlin's skeleton: works out where each piece goes, matching the Bedrock animations. Facing +z at yaw 0. */
public class Rig {
    public static final float SCALE = .9375f; public static final double TURN = 400, LEG = 24;     // short legs, so they shuffle
    public record Bone(String name, String parent, Vector3f pivot, Vector3f rot, boolean solid) {}
    public record Pose(Vector3f pos, Quaternionf rot) {}
    public record State(double t, double stride, double move, double bodyYaw, double headYaw, double headPitch) {}
    public final String who; public final List<Bone> bones = new ArrayList<>(); private final Map<String, Bone> by = new HashMap<>();
    public Rig(String who, List<String> lines) {
        this.who = who;
        for (String l : lines) {
            String[] a = l.trim().split(" "); if (a.length < 10 || !a[0].equals(who)) continue;
            float[] f = new float[7]; for (int i = 0; i < 7; i++) f[i] = Float.parseFloat(a[i + 3]);
            Bone b = new Bone(a[1], a[2], new Vector3f(-f[0], f[1], -f[2]), new Vector3f(-f[3], f[4], -f[5]), f[6] > 0); bones.add(b); by.put(b.name, b);      // turned to face +z
        }
        if (bones.isEmpty()) throw new IllegalStateException("No bones for " + who);
    }
    private static double sin(double deg) { return Math.sin(Math.toRadians(deg)); }
    public Map<String, Pose> pose(State s) {
        double t = s.t, leg = sin(s.stride + 90) * LEG * s.move, step = sin(s.stride) * s.move; Map<String, Pose> out = new LinkedHashMap<>();
        for (Bone b : bones) {
            Vector3f r = new Vector3f(b.rot), move = new Vector3f();
            switch (b.name) {
                case "root" -> r.y -= (float) s.bodyYaw;
                case "body" -> { move.y = (float) (sin(t * 100) * .1 + Math.abs(step) * .5); r.z += (float) (step * 5); }                     // a waddle
                case "head" -> r.add((float) s.headPitch, (float) -s.headYaw, 0);
                case "leg_l" -> { r.x += (float) leg; move.y = (float) (Math.max(0, step) * 1.2); }
                case "leg_r" -> { r.x -= (float) leg; move.y = (float) (Math.max(0, -step) * 1.2); }
                case "arm_l" -> r.x -= (float) (leg * .5);
                case "arm_r" -> r.x += (float) (leg * (who.equals("packrat") ? .1 : .5));
                case "ear_l" -> r.z += (float) (sin(t * 47) > .95 ? sin(t * 1100) * 8 : 0);
                case "ear_r" -> r.z += (float) (sin(t * 61 + 50) > .95 ? sin(t * 1100) * 8 : 0);
                case "ch_l", "ch_r" -> r.x += (float) (sin(t * 500) * 2.5);                                                                    // chewing
                case "sack", "pack" -> r.z += (float) (sin(s.stride + 40) * 3 * s.move);
                case "lid" -> r.x += (float) (Math.abs(step) * -5 + sin(t * 70) * 1.5);
                case "tail" -> r.y += (float) (sin(t * 110) * 10);
                case "tag", "lan" -> r.x += (float) (sin(t * 90) * 4 + sin(s.stride + 130) * 14 * s.move);
                default -> { }
            }
            Quaternionf q = new Quaternionf().rotationZYX((float) Math.toRadians(r.z), (float) Math.toRadians(r.y), (float) Math.toRadians(r.x)); Pose p = out.get(b.parent);
            if (p == null) out.put(b.name, new Pose(new Vector3f(b.pivot).add(move).mul(SCALE / 16), q));
            else out.put(b.name, new Pose(p.rot.transform(new Vector3f(b.pivot).sub(by.get(b.parent).pivot).add(move).mul(SCALE / 16)).add(p.pos), new Quaternionf(p.rot).mul(q)));
        }
        return out;
    }
}
