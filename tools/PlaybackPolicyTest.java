package com.implantsprint.learn;
public class PlaybackPolicyTest {
    private static int count;
    static void check(boolean b) { if(!b) throw new AssertionError("check " + (count+1)); count++; }
    public static void main(String[] args) {
        check(PlaybackPolicy.resume(-1,23000,90000)==23000);
        check(PlaybackPolicy.resume(1000,23000,90000)==1000);
        check(PlaybackPolicy.resume(999999,23000,90000)==90000);
        check(PlaybackPolicy.resume(-1,90000,90000)==0);
        check(PlaybackPolicy.resume(-1,-5,90000)==0);
        check(PlaybackPolicy.resume(-1,15000,-9223372036854775807L)==15000);
        check(PlaybackPolicy.speed(Float.NaN)==1f);
        check(PlaybackPolicy.speed(4f)==3f);
        check(PlaybackPolicy.speed(0f)==.25f);
        check(PlaybackPolicy.font(100f)==32f);
        check(PlaybackPolicy.font(1f)==10f);
        check(PlaybackPolicy.volume(-2f)==0f);
        check(PlaybackPolicy.volume(2f)==1f);
        check(PlaybackPolicy.zoom(8)==2);
        check(PlaybackPolicy.offset(100000)==60000);
        check(PlaybackPolicy.offset(-100000)==-60000);
        check(PlaybackPolicy.mode("dual",true,true).equals("dual"));
        check(PlaybackPolicy.mode("dual",false,true).equals("en"));
        check(PlaybackPolicy.mode("ar",true,false).equals("ar"));
        check(PlaybackPolicy.mode("en",false,false).equals("off"));
        check(PlaybackPolicy.mode("off",true,true).equals("off"));
        check(PlaybackPolicy.due(5000,0));
        check(!PlaybackPolicy.due(4999,0));
        check(!PlaybackPolicy.due(0,5000));
        System.out.println("PlaybackPolicy: "+count+"/"+count+" checks passed");
    }
}
