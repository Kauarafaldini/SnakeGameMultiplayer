import javax.swing.*;
import java.awt.*;
import java.awt.event.*;
import java.io.*;
import java.net.*;
import java.util.*;

public class Client extends JPanel implements KeyListener {

    Socket socket;
    BufferedReader in;
    PrintWriter out;

    int myId;

    Map<Integer, java.util.List<Point>> snakes = new HashMap<>();
    int appleX, appleY;

    public Client() throws Exception {
        socket = new Socket("192.169.32.53", 5010);

        in = new BufferedReader(new InputStreamReader(socket.getInputStream()));
        out = new PrintWriter(socket.getOutputStream(), true);

        setPreferredSize(new Dimension(500, 500));
        setBackground(Color.BLACK);
        setFocusable(true);
        addKeyListener(this);

        new Thread(this::listenServer).start();
    }

    void listenServer() {
        try {
            String msg;
            while ((msg = in.readLine()) != null) {

                if (msg.startsWith("ID:")) {
                    myId = Integer.parseInt(msg.split(":")[1]);
                    continue;
                }

                parseState(msg);
                repaint();
            }
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    void parseState(String msg) {
        snakes.clear();

        String[] parts = msg.split("\\|");

        for (String part : parts) {

            if (part.startsWith("APPLE")) {
                String[] coords = part.split(":")[1].split(",");
                appleX = Integer.parseInt(coords[0]);
                appleY = Integer.parseInt(coords[1]);
            }

            if (part.startsWith("S")) {
                int id = Integer.parseInt(part.substring(1, part.indexOf(":")));
                String body = part.split(":")[1];

                java.util.List<Point> list = new ArrayList<>();

                for (String p : body.split(";")) {
                    if (p.isEmpty()) continue;
                    String[] xy = p.split(",");
                    list.add(new Point(Integer.parseInt(xy[0]), Integer.parseInt(xy[1])));
                }

                snakes.put(id, list);
            }
        }
    }

    @Override
    protected void paintComponent(Graphics g) {
        super.paintComponent(g);

        // maçã
        g.setColor(Color.RED);
        g.fillRect(appleX, appleY, 20, 20);

        // cobras
        for (int id : snakes.keySet()) {
            if (id == myId) g.setColor(Color.GREEN);
            else g.setColor(Color.WHITE);

            for (Point p : snakes.get(id)) {
                g.fillRect(p.x, p.y, 20, 20);
            }
        }
    }

    void send(String dir) {
        out.println(dir);
    }

    @Override
    public void keyPressed(KeyEvent e) {
        switch (e.getKeyCode()) {
            case KeyEvent.VK_UP: send("UP"); break;
            case KeyEvent.VK_DOWN: send("DOWN"); break;
            case KeyEvent.VK_LEFT: send("LEFT"); break;
            case KeyEvent.VK_RIGHT: send("RIGHT"); break;
        }
    }

    @Override public void keyReleased(KeyEvent e) {}
    @Override public void keyTyped(KeyEvent e) {}

    public static void main(String[] args) throws Exception {
        JFrame frame = new JFrame("Snake Multiplayer");

        frame.add(new Client());
        frame.pack();
        frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        frame.setLocationRelativeTo(null);
        frame.setVisible(true);
    }
}